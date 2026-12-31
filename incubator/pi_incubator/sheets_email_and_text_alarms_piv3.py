#!/home/carl/Git_Projects/incubator/incubator/pi_incubator/envH/bin/python
import time
import pandas as pd
import requests
import csv
import datetime
import numpy as np
import ssl
import smtplib
from email.message import EmailMessage
#id for this incubator
sheet_id_piv3 = "1hSCYcqZy8icTysjQvIpzSrIRZ4_5TaVu3ChAG2jU4Lg"


from twilio.rest import Client
import sys
import select





def parse_incoming_texts():

    path = "/home/cjchandler/"
    filename = "twiliokey.txt"
    f = open(path + filename, "r")
    sid_string = (f.readline())
    auth_string = (f.readline())


    TWILIO_ACCOUNT_SID = sid_string
    TWILIO_AUTH_TOKEN = auth_string
    twilio_api = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

    smslist = twilio_api.messages.stream()
    direction = "nan"
    timestamp= -1
    for x in smslist:
        if(x.direction == 'inbound'):
            #get the most recent message that I texted to twilio number
            print( x.date_sent.timestamp() )
            print( x.direction)
            timestamp = x.date_sent.timestamp()
            try:
                partslist =  x.body.split(' ')
                if partslist[0] == 'Stop':
                    return float(partslist[1]) , timestamp
                if partslist[0] == 'Reset':
                    return 0 , timestamp
            except:
                send_message("I can't parse the last text command you sent, try again")
                return 0 , timestamp

def send_message( message_string):
    path = "/home/cjchandler/"
    filename = "twiliokey.txt"
    f = open(path + filename, "r")
    sid_string = (f.readline())
    auth_string = (f.readline())

    print(sid_string.rstrip())
    print(auth_string.rstrip())

    TWILIO_ACCOUNT_SID = sid_string.rstrip()
    TWILIO_AUTH_TOKEN = auth_string.rstrip()
    twilio_api = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


    try:
        hrs_alarm_paused, incoming_timestamp = parse_incoming_texts()
        print( "last incoming text was at " , incoming_timestamp , " with hrs pause = " , hrs_alarm_paused)
        if time.time() > hrs_alarm_paused*60*60.0 + incoming_timestamp:
        
            message = client.messages.create(
            from_='+19854974121',
            body=message_string,
            to='+19023077435')
            return 0
        
        else: 
            print("too soon for another text message because of user pause")
            return 0 

    except:
        print("twillo not working")
        return 1










class monitor_dual_alarms: #this sends emails for non urgent alarms and text messages for the urgent ones. Really only high temp is urgent  
    def __init__(self , incubator_id ,sheet_id , pathname_for_email ):
        try: 
            self.incubator_id  = incubator_id
            self.sheet_id = sheet_id
            self.pathname_for_email = pathname_for_email
            
            self.last_email_timestamp = 0 
            self.last_text_timestamp = 0 
            # Define email sender and receiver
            
            self.email_sec_interval = 60*60*3.0 
            self.text_sec_interval = 60*1.0
            
            self.email_message = ""
            self.text_message = ""
            
            

            

        except:
            print("couldn't setup") 
            quit()
            
    def send_email( self ):
        #load the app pasword for google, the sending email, and the recieving email
        secrets = [] 
        with open(self.pathname_for_email, "r", encoding="utf-8") as file:
            for line in file:
                # .strip() removes the trailing newline character (\n)
                secrets.append( (line.strip()) )
        
        
        msg = EmailMessage()
        msg["Subject"] = self.incubator_id+ " pythonanywhere alarm "
        msg["From"] = secrets[1]
        msg["To"] = secrets[2]
        msg.set_content( self.email_message + "\n\n" + "live raw data at: https://docs.google.com/spreadsheets/d/"+self.sheet_id+"/edit?gid=0#gid=0" )

        # Send the email securely via Gmail's SMTP server
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(secrets[1], secrets[0])
            server.send_message(msg)
        
        
    def send_text(self ):
        send_message( self.text_message + "\n\n" + "live raw data at: https://docs.google.com/spreadsheets/d/"+self.sheet_id+"/edit?gid=0#gid=0" )
        
        
    
    def get_latest_data(self ):
        gid = "0"  # Tab ID (0 is the first tab)
        url = "https://docs.google.com/spreadsheets/d/"+self.sheet_id+"/export?format=csv"

        df = pd.read_csv(url)
        last_row = df.iloc[-1].to_dict()
        print(last_row)
        return last_row









    def check_data(self , data_line ):
        
        #1 is it recent enough? 
        if data_line["timestamp"] + 60*8.0 < time.time(): 
            #alarm! it's not updating, maybe incubator is dead, powered off 
            self.email_message = self.email_message + self.incubator_id + " has not updated google sheet in 8 min " + time.ctime() + "\n"
        if data_line["T1"] > 39.0 or data_line["T2"] > 39.0: 
            #alarm! too hot! send text message
            self.text_message = self.text_message + self.incubator_id + " is too hot "+ str(data_line["T1"]) + " " + str(data_line["T2"]) + time.ctime() + "\n"

        if data_line["T1"] < 37.0 or data_line["T2"] > 37.0:
            #alarms! too cold
            self.email_message = self.email_message+self.incubator_id + " is too cold "+ str(data_line["T1"]) + " " + str(data_line["T2"]) + time.ctime() + "\n"

        
        if (data_line["H1"] > data_line["target_humidity"] + 0.03) or (data_line["H1"] < data_line["target_humidity"] - 0.03):
            #alarms humidity
            self.email_message = self.email_message+self.incubator_id + " is off humidity "+ str(data_line["H1"]) + " target is: " + str(data_line["target_humidity"]) + time.ctime() + "\n"


    def send_messages_as_needed(self):
        #emails? 
        if self.email_message != "":
            if time.time() > self.last_email_timestamp + self.email_sec_interval: 
                self.send_email() 
                self.email_message = ""
                self.last_email_timestamp = time.time() 
                
        #texts?
        if self.text_message != "":
            if time.time() > self.last_text_timestamp + self.text_sec_interval: 
                self.send_text() 
                self.text_message = ""
                self.last_text_timestamp = time.time() 

    def do_monitoring(self): 
        data_line = self.get_latest_data()
        self.check_data(data_line) 
        self.send_messages_as_needed()
    

M = monitor_dual_alarms( "piV3" , sheet_id_piv3 , "/home/cjchandler/Desktop/googleappcode.txt")
M.do_monitoring()
