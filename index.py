import pandas as pd

import csv
import os
from datetime import *
ULS = input(str("ULS FILE NAME:  "))

df = pd.read_csv(ULS+".csv", encoding='ISO-8859-1')

#df = pd.read_csv("C:\Users\chand\Downloads\sensor_work\2025_1.csv", encoding='ISO-8859-1')

#df = pd.read_csv("C:/Users/chand/Downloads/sensor_work/2025_1.csv", encoding='ISO-8859-1')

ADV_SP = int(input("Enter ADV file SP: "))
ADV_EP = int(input("Enter ADV file EP: "))+1
TYPE = input(str("ADV FILE TYPE (e.g. CSV,XLSX): "))
fields = ["Corrected Velocity.X (m/s)(Mean)","Corrected Velocity.Y (m/s)(Mean)","Corrected Velocity.Z (m/s)(Mean)","u'^2(Mean)","v'^2(Mean)","w'^2(Mean)","u'v'(Mean)","v'w'(Mean)","u'w'(Mean)","TKE","StartPoint","EndPoint","Order","MKE"]

while 1:
    start_threshold = int(input("START POINT: "))
    end_threshold = int(input("END POINT: "))
    order = str(input("ENTER ORDER (UP/DOWN): "))
    for i in range(ADV_SP,ADV_EP):
        if TYPE == "XLSX":
            df1 = pd.read_excel("2025_"+str(i)+".xlsx")
        elif TYPE == "CSV":
            df1 = pd.read_csv("2025_"+str(i)+".csv", encoding='ISO-8859-1')
        ReportFile = "Report_2025_"+str(i)+""+ULS+"@"+str(date.today())+".csv"
        with open (ReportFile,'a') as file:
            csvwriter = csv.writer(file)
            csvwriter.writerow(fields)
        #df['Datetime']= df['Date']+ ' ' + df['Time']
        #df['Datetime']=pd.to_datetime(df['Datetime'])

        
        df['Datetime'] = pd.to_datetime(df['Date'] + ' ' + df['Time'], format='%d-%m-%Y %H:%M:%S', errors='coerce')
        
        df_dup=df.drop_duplicates()
        df_dup['gradient']=df_dup['Level'].pct_change()

        df1['Datetime']= df1['Date']+ ' ' + df1['Time'] #'Local time'
        #df1['Datetime']=pd.to_datetime(df1['Datetime'])
        df1['Datetime'] = pd.to_datetime(df1['Datetime'], format='%d-%m-%Y %H:%M:%S', errors='coerce')

        df_master=pd.merge(df_dup[['Datetime','Level','gradient']],df1,how='inner',on='Datetime')
        df_master.insert(6, "u'", ((df_master['Corrected Velocity.X (m/s)']) - ((df_master['Corrected Velocity.X (m/s)'])).mean()))
        df_master.insert(8,"v'",((df_master['Corrected Velocity.Y (m/s)']) - ((df_master['Corrected Velocity.Y (m/s)'])).mean()))
        df_master.insert(10,"w'",((df_master['Corrected Velocity.Z (m/s)']) - ((df_master['Corrected Velocity.Z (m/s)'])).mean()))
        df_master.insert(11,"u'v'",df_master["u'"]*df_master["v'"])
        df_master.insert(12,"v'w'",df_master["v'"]*df_master["w'"])
        df_master.insert(13,"u'w'",df_master["u'"]*df_master["w'"])

        df_master['Level'] = df_master['Level'].fillna(0).astype(int)  # Replace 0 with appropriate filler

        #df_master['Level']=df_master['Level'].astype(int)

        empty = pd.DataFrame(list()).to_csv("Final.csv")
        if order=="UP":
            UP=pd.DataFrame(list()).to_csv("UP_"+str(start_threshold)+"_"+str(end_threshold)+"_"+str(i)+".csv")
        if order=="DOWN":
            DOWN=pd.DataFrame(list()).to_csv("DOWN_"+str(end_threshold)+"_"+str(start_threshold)+"_"+str(i)+".csv")
        start_index=0
        end_index=0
        break_scale=0
        start_assigned=0
        start_list=[]
        end_list=[]
        cnt = 0
        
        print(df_master.columns)


        if order == "UP":
            
            for index, row in df_master.iterrows():
                if row['Level']==start_threshold and row['gradient']>0:
                    if start_assigned==0:
                        start_index=index
                        start_assigned=1
                        break_scale=1
                        start_list.append(row['Level'])
                if break_scale==1:
                    if row['Level']==end_threshold + 1:
                        end_index=index
                        break_scale=0
                        start_assigned=0
                        end_list.append(row['Level'])
                        cnt+=1
                        df_master.loc[start_index:end_index-1,:].where((df_master["SNR.Beam1 (dB)"] > 15) & (df_master["SNR.Beam2 (dB)"] > 15) & (df_master["Correlation Score.Beam1 (%)"] > 80) & (df_master["Correlation Score.Beam2 (%)"] > 80) &(df_master["Corrected Velocity.X (m/s)"] < 0)).dropna().to_csv('UP_'+str(start_threshold)+'_'+str(end_threshold)+' '+str(cnt)+'.csv')     
                        Final = pd.read_csv("Final.csv")
                        up=pd.read_csv("UP_"+str(start_threshold)+"_"+str(end_threshold)+"_"+str(i)+".csv")
                        ongoing = pd.read_csv("UP_"+str(start_threshold)+"_"+str(end_threshold)+" "+str(cnt)+".csv")
                        pd.concat([up,ongoing]).to_csv("UP_"+str(start_threshold)+"_"+str(end_threshold)+"_"+str(i)+".csv", index=False)
                        os.remove("UP_"+str(start_threshold)+"_"+str(end_threshold)+' '+str(cnt)+".csv")
                        pd.concat([Final,ongoing]).to_csv("Final.csv")
                        

        elif order == "DOWN":
            for index, row in df_master.iterrows():
                if row['Level']==end_threshold and row['gradient']<0:
                    if start_assigned==0:
                        start_index=index
                        start_assigned=1
                        break_scale=1
                        start_list.append(row['Level'])
                if break_scale==1:
                    if row['Level']==start_threshold-1:
                        end_index=index
                        break_scale=0
                        start_assigned=0
                        end_list.append(row['Level'])
                        cnt+=1
                        df_master.loc[start_index:end_index-1,:].where((df_master["SNR.Beam1 (dB)"] > 15) & (df_master["SNR.Beam2 (dB)"] > 15) & (df_master["Correlation Score.Beam1 (%)"] > 80) & (df_master["Correlation Score.Beam2 (%)"] > 80) &(df_master["Corrected Velocity.X (m/s)"] < 0)).dropna().to_csv('DOWN_'+str(end_threshold)+'_'+str(start_threshold)+' '+str(cnt)+'.csv')     
                        Final = pd.read_csv("Final.csv")
                        down=pd.read_csv("DOWN_"+str(end_threshold)+"_"+str(start_threshold)+"_"+str(i)+".csv")
                        ongoing = pd.read_csv("DOWN_"+str(end_threshold)+"_"+str(start_threshold)+' '+str(cnt)+".csv")
                        pd.concat([down,ongoing]).to_csv("DOWN_"+str(end_threshold)+'_'+str(start_threshold)+"_"+str(i)+".csv", index=False)
                        os.remove("DOWN_"+str(end_threshold)+"_"+str(start_threshold)+' '+str(cnt)+".csv")
                        pd.concat([Final,ongoing]).to_csv("Final.csv")
        
        
        df_master.rename(columns={
    "u'": "u_prime",
    "v'": "v_prime",
    "w'": "w_prime",
    "u'v'": "uv_prime",
    "v'w'": "vw_prime",
    "u'w'": "uw_prime"
}, inplace=True)
        df_master.to_csv("Final.csv", index=False)
    
        df_master_final = pd.read_csv("Final.csv")
        print(df_master_final.columns.tolist())
        df_master_final.rename(columns={
    "u'": "u_prime",
    "v'": "v_prime",
    "w'": "w_prime",
    "u'v'": "uv_prime",
    "v'w'": "vw_prime",
    "u'w'": "uw_prime"
}, inplace=True)

        """
        P1 = pow(df_master_final["u'"], 2).mean()
        P2 = pow(df_master_final["v'"],2).mean()
        P3 = pow(df_master_final["w'"],2).mean()
        P4 = df_master_final["u'v'"].mean()
        P5 = df_master_final["v'w'"].mean()
        P6 = df_master_final["u'w'"].mean()
        P7 = (df_master_final["Corrected Velocity.X (m/s)"].mean())
        P8 = (df_master_final["Corrected Velocity.Y (m/s)"].mean())
        P9 = (df_master_final["Corrected Velocity.Z (m/s)"].mean())
        P10 = (pow(df_master_final["u'"],2).mean()+ pow(df_master_final["v'"],2).mean()+pow(df_master_final["w'"],2).mean())/2
        P11 = start_threshold
        P12 = end_threshold
        P13 = order
        P14 = (pow(df_master_final["Corrected Velocity.X (m/s)"],2).mean()+ pow(df_master_final["Corrected Velocity.Y (m/s)"],2).mean()+pow(df_master_final["Corrected Velocity.Z (m/s)"],2).mean())/2
        
        """

        P1 = pow(df_master_final["u_prime"], 2).mean()   # u'^2 (mean)
        P2 = pow(df_master_final["v_prime"], 2).mean()   # v'^2 (mean)
        P3 = pow(df_master_final["w_prime"], 2).mean()   # w'^2 (mean)
        P4 = df_master_final["uv_prime"].mean()          # u'v' (mean)
        P5 = df_master_final["vw_prime"].mean()          # v'w' (mean)
        P6 = df_master_final["uw_prime"].mean()          # u'w' (mean)
        P7 = df_master_final["Corrected Velocity.X (m/s)"].mean()  # mean corrected velocity X
        P8 = df_master_final["Corrected Velocity.Y (m/s)"].mean()  # mean corrected velocity Y
        P9 = df_master_final["Corrected Velocity.Z (m/s)"].mean()  # mean corrected velocity Z
        P10 = (P1 + P2 + P3) / 2                           # TKE (Turbulent Kinetic Energy)
        P11 = start_threshold                              # start threshold input
        P12 = end_threshold                                # end threshold input
        P13 = order                                        # order input ("UP" or "DOWN")
        P14 = (pow(df_master_final["Corrected Velocity.X (m/s)"], 2).mean() + 
                pow(df_master_final["Corrected Velocity.Y (m/s)"], 2).mean() + 
                pow(df_master_final["Corrected Velocity.Z (m/s)"], 2).mean()) / 2  # MKE (Mean Kinetic Energy)

        
        row = [P7,P8,P9,P1,P2,P3,P4,P5,P6,P10,P11,P12,P13,P14]
        with open (ReportFile,'a') as file:
            csvwriter = csv.writer(file)
            csvwriter.writerow(row)
        print("\n"+ReportFile+"\n")
        print("V1/X/E(Mean):  ",P7)
        print("V2/Y/N(Mean):  ",P8)
        print("V3/Z/U(Mean):  ",P9)
        print("u'^2(Mean):  ",P1)
        print("v'^2(Mean):  ",P2)
        print("w'^2(Mean):  ",P3)
        print("u'v'(Mean):  ",P4)
        print("v'w'(Mean):  ",P5)
        print("u'w'(Mean):  ",P6)
        print("TKE:  ",P10)
        print("MKE:  ",P14)
    print("\nEnter CTRL+C anytime to quit\n")
