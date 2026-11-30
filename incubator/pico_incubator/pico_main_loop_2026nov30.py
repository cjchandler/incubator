


#full pico control loop

#sensor reading funcs
import time
from machine import I2C, Pin
import network
import urequests
import ujson
import time
import ntptime

secrets = []
with open("piv4_google_urls.txt", "r") as f:
    for line in f:
        secrets.append(line.strip()) # .strip() removes extra newlines


# Wi-Fi Credentials
WIFI_SSID = secrets[0]
WIFI_PASS = secrets[1]

# Google Apps Script Web App URL piv4 
WEB_APP_URL = secrets[2]
WEB_STAGE_DATA_URL = secrets[3]

wlan = network.WLAN(network.STA_IF)


#built in switches
s_start = Pin(18, Pin.IN, Pin.PULL_UP)
s_centre = Pin(26, Pin.IN, Pin.PULL_UP)
s7_front = Pin(16, Pin.IN, Pin.PULL_UP)
s6_rear = Pin(17, Pin.IN, Pin.PULL_UP)

led = machine.Pin("LED", machine.Pin.OUT)


#outputs:
ssrBoost = Pin(2, Pin.OUT)
ssr12Heat = Pin(3, Pin.OUT)
ssrHumidity = Pin(7, Pin.OUT)
motorVentOn = Pin(11, Pin.OUT)
motorSwingFront = Pin(8, Pin.OUT)
motorSwingRear = Pin(19, Pin.OUT)


i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=100000)
devices = i2c.scan()
print("I2C devices found:", [hex(d) for d in devices])
co2_online = False

def crc8(data: bytes) -> int:
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x31) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc

def send_cmd(cmd: int) -> None:
    i2c.writeto(0x62, bytes([(cmd >> 8) & 0xFF, cmd & 0xFF]))

def is_data_ready() -> bool:
    send_cmd(0xE4B8)
    time.sleep_ms(1)
    buf = i2c.readfrom(0x62, 3)
    if crc8(buf[0:2]) != buf[2]:
        return False
    status = (buf[0] << 8) | buf[1]
    return (status & 0x07FF) != 0

try:
    send_cmd(0x21B1)  # start_periodic_measurement
    co2_online = True
except:
    print("couldn't start co2 measurements")

def read_CO2ppm( i2c , co2_flag):
    
    
    try:
        if co2_flag == False:
            send_cmd(0x21B1)
        
        SCD40_ADDR = 0x62
        for a in range( 0 , 5): 
            if is_data_ready():
                send_cmd(0xEC05)
                time.sleep_ms(1)
                buf = i2c.readfrom(SCD40_ADDR, 9)
                for i in range(0, 9, 3):
                    if crc8(buf[i : i + 2]) != buf[i + 2]:
                        raise ValueError("SCD40 CRC mismatch")

                co2_raw = (buf[0] << 8) | buf[1]
                t_raw = (buf[3] << 8) | buf[4]
                rh_raw = (buf[6] << 8) | buf[7]

                co2ppm = float(co2_raw)
                temp_c = -45.0 + 175.0 * (t_raw / 65535.0)
                rh = 1.0 * (rh_raw / 65535.0)
                return co2ppm, temp_c, rh
            else:
                time.sleep(0.2)
            
        return 0, -500 , -501
        
    except:
        return -600 , -600 , -601


    
        

def read_T1H1(i2c):
    try:
        SHT40_ADDR = 0x44
        CMD_MEASURE_HIGH = b"\xfd"

        i2c.writeto(SHT40_ADDR, CMD_MEASURE_HIGH)
        time.sleep_ms(10)
        data = i2c.readfrom(SHT40_ADDR, 6)

        raw_temp = (data[0] << 8) | data[1]
        raw_rh = (data[3] << 8) | data[4]

        temp_c = -45.0 + (175.0 * raw_temp / 65535.0)
        rh = -6.0 + (125.0 * raw_rh / 65535.0)
        rh = max(0.0, min(100.0, rh))

        print(f"Temperature1: {temp_c:.2f} C | Humidity1: {rh:.2f} %")
        return temp_c , rh/100.0
    except:
        return -400 , -401 

def read_T2H2(i2c):
    try:
        ADDR = 0x45
    # High repeatability measurement command, clock stretching disabled
        CMD_MEASURE_HIGH = b"\x24\x00"
        
        
        i2c.writeto(ADDR, CMD_MEASURE_HIGH)
        time.sleep_ms(20)
        data = i2c.readfrom(ADDR, 6)

        temp_raw = (data[0] << 8) | data[1]
        hum_raw = (data[3] << 8) | data[4]

        temp_c = -45 + (175 * (temp_raw / 65535.0))
        humidity =  (hum_raw / 65535.0)
        humidity = max(0.0, min(1.0, humidity))
        print(f"Temp2: {temp_c:.2f} C  | Humidity2: {humidity:.2f}%")
      
        return temp_c , humidity
    except:
        return -300 , -301





def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Connecting to Wi-Fi...")
        wlan.connect(WIFI_SSID, WIFI_PASS)
        while not wlan.isconnected():
            time.sleep(1)
    #print("Connected! IP Address:", wlan.ifconfig()[0])

def send_data_to_sheets(data_dict):
    payload = data_dict
    headers = {"Content-Type": "application/json"}
    
    try:
        # Step 1: Initiate POST request to the script deployment
        print("Sending request...")
        response = urequests.post(WEB_APP_URL, json=payload, headers=headers)
        
        # Step 2: Manually handle Google Apps Script 302 redirection
        if response.status_code == 302:
            redirect_url = response.headers.get("Location")
            response.close()
            # Send an explicit GET or POST to the target redirected URL
            response = urequests.get(redirect_url)
            
        print("Response Code:", response.status_code)
        print("Server Response:", response.text)
        response.close()
        
    except Exception as e:
        print("Error encountered:", e)

def read_stage_data_from_sheets():
    try:
    print("Fetching data from Google Sheets...")
    # urequests handles the HTTPS redirect automatically
    response = urequests.get(WEB_STAGE_DATA_URL)
    
    if response.status_code == 200:
        # Parse the JSON payload into a Python object
        sheet_data = ujson.loads(response.text)
        print("\n--- Data Retrieved Successfully ---")
        
        days = []
        tempC = []
        humidity = []
        co2ppm = []
        # Iterating through the rows
        for row in sheet_data:
            print(row)
            days.append(row[0])
            tempC.append(row[1])
            humidity.append(row[2])
            co2pp.append(row[3])
            
        return days, tempC , humidity , co2ppm 
            
    else:
        print(f"Failed to fetch data. Status code: {response.status_code}")
        
    response.close()

    except Exception as e:
        print("An error occurred:", e)






#data struct
data_line  = {}
data_line["timestamp"] = time.time()

data_line["T1"] = -100 #main control high accuracy thermometer
data_line["H1"] = - 0.9 #main humidity

data_line["T2"] = -102 #secondary thermometer
data_line["H2"] = - 0.92 #second humidity

data_line["CO2ppm"] = 1

data_line["current_stage_start_timestamp"] = 1 #when did this incubation process start

data_line["front_switch"] = -1
data_line["rear_switch"] = -1
data_line["centering_switch"] = -1
data_line["start_switch"] = -1

data_line["boost_on"] = 0
data_line["heat12_on"] = 0
data_line["humidity_on"] = 0
data_line["venting_on"] = 0
data_line["turning_direction"] = 0 #1 is tilting torwards front 

data_line["target_temperature_C"] = 37.5
data_line["target_humidity"] = 0.7
data_line["target_CO2ppm"] = 4000 

while True:
    data_line["timestamp"] = time.time()

    #check sensors
    #read main temp:
    data_line["T1"] , data_line["H1"] = read_T1H1(i2c)
    data_line["T2"] , data_line["H2"] = read_T2H2(i2c)
    data_line["CO2ppm"] , nul , nul1 = read_CO2ppm( i2c , co2_online)
    
    data_line["front_switch"] = s7_front.value()
    data_line["rear_switch"] = s6_rear.value()
    data_line["centering_switch"] = s_centre.value()
    data_line["start_switch"] = s_start.value()

    

    #decide what to do
    #should we boost?
    if data_line["T1"] < (data_line["target_temperature_C"] - 0.6):
        data_line["boost_on"] = 1
    else:
        data_line["boost_on"] = 0
    
    #should we run humidity?
    if data_line["H1"] < data_line["target_humidity"]  -0.02:
        data_line["humidity_on"] = 1
    if data_line["H1"] >= data_line["target_humidity"]  +0.02:
        data_line["humidity_on"] = 0
    
    #should we run 12v heater?
    if data_line["T1"] < (data_line["target_temperature_C"]):
        data_line["heat12_on"] = 1
    else:
        data_line["heat12_on"] = 0
    
    #should we vent?
    if data_line["CO2ppm"] > data_line["target_CO2ppm"] and data_line["T1"] >= (data_line["target_temperature_C"] -0.2):
        data_line["venting_on"] = 1
    else:
        data_line["venting_on"] = 0 
    
    #should we turn?
    time_tuple = time.localtime()
    current_hour_utc = time_tuple[3]
    if current_hour_utc%2 == 0:    
        data_line["turning_direction"] = 1
    else:
        data_line["turning_direction"] = -1



    #set outputs
    if data_line["boost_on"] == 0:
        ssrBoost.value(0)
    if data_line["boost_on"] == 1:
        ssrBoost.value(1)
    
    if data_line["heat12_on"] == 0:
        ssr12Heat.value(0)
    if data_line["heat12_on"] == 1:
        ssr12Heat.value(1)
        
    if data_line["humidity_on"] == 0:
        ssrHumidity.value(0)
    if data_line["humidity_on"] == 1:
        ssrHumidity.value(1)
        
    if data_line["venting_on"] == 0:
        motorVentOn.value(0)
    if data_line["venting_on"] == 1:
        motorVentOn.value(1)
    
    if data_line["turning_direction"] == 0:
        motorSwingFront.value(0)
        motorSwingRear.value(0)

    if data_line["turning_direction"] == 1:
        motorSwingFront.value(1)
        motorSwingRear.value(0)
    
    if data_line["turning_direction"] == -1:
        motorSwingFront.value(0)
        motorSwingRear.value(1)

    ts = time.time()
    #print(ts)
    cycle_end = ts+ 10 
    #print(cycle_end) 

    while (cycle_end)> time.time():
        #use this dead time for uploading, and listening for a centering command
        data_line["centering_switch"] = s_centre.value()
        if data_line["start_switch"] != s_start.value():
            data_line["current_stage_start_timestamp"]= time.time()
            led.on()
            time.sleep(0.9)
            led.off()

        
        #connect to wifi
        connect_wifi()
        if int(time.time())%50 == 0:
            ntptime.settime()
            send_data_to_sheets(data_line)
        #upload data to google sheets
            
        #update our incubator targets from stage lists
        days, tempC , humidity , co2ppm  = read_stage_data_from_sheets()
            
        time.sleep(0.1)
        
    print("end of cycle. T1= " + str(data_line["T1"]) + " T2 = " + str(data_line["T2"]) + " co2 = " +str(data_line["CO2ppm"]) ) 
    




