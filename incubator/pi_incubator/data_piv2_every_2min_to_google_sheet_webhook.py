#!/home/carl/Git_Projects/incubator/incubator/pi_incubator/envH/bin/python
import time
import pandas as pd
import requests
import csv
import datetime
import numpy as np




# ~ webhook_url_path = "/home/cjchandler/Desktop/googlesheetwebhookurl_piv2.txt"
webhook_url_path = "/home/carl/Desktop/googlesheetwebhookurl_piv2.txt"
WEB_APP_URL = ""
with open(webhook_url_path, 'r', encoding='utf-8') as f:
    WEB_APP_URL = f.read()
    WEB_APP_URL = WEB_APP_URL.strip()
    print(WEB_APP_URL)





def send_data_to_sheets(data_dict):
    global WEB_APP_URL
    payload = data_dict
    headers = {"Content-Type": "application/json"}
    
    try:
        # Step 1: Initiate POST request to the script deployment
        print("Sending request...")
        response = requests.post(WEB_APP_URL, json=payload, headers=headers)
        
        # Step 2: Manually handle Google Apps Script 302 redirection
        if response.status_code == 302:
            redirect_url = response.headers.get("Location")
            response.close()
            # Send an explicit GET or POST to the target redirected URL
            response = requests.get(redirect_url)
            
        print("Response Code:", response.status_code)
        print("Server Response:", response.text)
        response.close()
        
    except Exception as e:
        print("Error encountered:", e)


while True: 
	try: 
		df = pd.DataFrame()
		filepath = "/home/carl/Git_Projects/incubator/incubator/pi_incubator/datalog/today_data_piV2.csv"
		#filepath = "/home/cjchandler/Git_Projects/incubator_public/incubator/pi_incubator/datalog/today_data_piV2.csv"
		#look at the pandas thing for last timestamp
		df = pd.read_csv(filepath)
			
		#now every 2 min, look at the parameters and end alarms 
		print( int(time.time())%120 )
		
		#repack the data for sheets: 
		
		
		#sheet.appendRow([data.timestamp, data.T1, data.H1 , data.T2,   data.H2,    data.CO2ppm,    data.current_stage_start_timestamp, data.front_switch,  data.rear_switch,   data.centering_switch,  data.start_switch,  data.boost_on,  data.heat12_on, data.humidity_on,   data.venting_on,    data.turning_direction, data.target_temperature_c , data.target_humidity, data.target_CO2ppm]);
		#experiment_state_timestamp save_interval_secs  last_save_timestamp temperature_1_C humidity_1  temperature_2_C egg_turning_on  target_temperature  boost_temperature   cooling_start_temperature   heating_proportional_Cf heating_integral_Cf heating_derivitive_Cf   target_humidity range_humidity  control_change_minimum_secs last_control_change_timestamp   front_turn_switch   rear_turn_switch    top_switch  venting_state   last_venting_timestamp  exhaust_on  humidifyer_on   heater_on   boost_on    CO2ppm  fan_on


		data_line  = {}
		data_line["timestamp"] = float(df['last_save_timestamp'].iloc[-1])

		data_line["T1"] = float(df['temperature_1_C'].iloc[-1]) #main control high accuracy thermometer
		data_line["H1"] = float(df['humidity_1'].iloc[-1]) #main humidity

		data_line["T2"] =  float(df['temperature_2_C'].iloc[-1])#secondary thermometer
		data_line["H2"] = -0.92 #second humidity

		data_line["CO2ppm"] = -500 #float(df['CO2ppm'].iloc[-1])

		data_line["current_stage_start_timestamp"] = 1 #when did this incubation process start
			
		data_line["front_switch"] = bool(df['front_turn_switch'].iloc[-1])
		data_line["rear_switch"] = bool(df['rear_turn_switch'].iloc[-1])
		data_line["centering_switch"] = bool(df['top_switch'].iloc[-1])
		data_line["start_switch"] = -1
			
		data_line["boost_on"] = bool(df['boost_on'].iloc[-1])
		data_line["heat12_on"] = bool(df['heater_on'].iloc[-1])
		data_line["humidity_on"] = bool(df['humidifyer_on'].iloc[-1])
		data_line["venting_on"] = bool(df['exhaust_on'].iloc[-1])
		data_line["turning_direction"] = 0 #1 is tilting torwards front 

		data_line["target_temperature_C"] = float(df['target_temperature'].iloc[-1])
		data_line["target_humidity"] = float(df['target_humidity'].iloc[-1])
		data_line["target_CO2ppm"] = -500   
		
		print(data_line)
		
		send_data_to_sheets(data_line)
		
		print("sent to sheet. now waiting 2 min")
		time.sleep(120) 
	except Exception as e:
		print(f"An error occurred: {e}")

    
    
