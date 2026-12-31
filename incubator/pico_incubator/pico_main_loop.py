


#full pico control loop

#sensor reading funcs
import time
from machine import I2C, Pin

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

def readCO2ppm( i2c , co2_flag):
    
    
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


    
        

def readT1H1(i2c):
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








#data struct
data_line  = {}
data_line["timestamp"] = time.time()

data_line["T1"] = -100 #main control high accuracy thermometer
data_line["H1"] = - 0.9 #main humidity

data_line["T2"] = -102 #secondary thermometer
data_line["H2"] = - 0.92 #second humidity

data_line["CO2ppm"] = 001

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



#check sensors
#read main temp:
data_line["T1"] , data_line["H1"] = readT1H1(i2c)
data_line["T2"] , data_line["H2"] = readT2H2(i2c)
data_line["CO2ppm"] = readCO2ppm( i2c , co2_online)


#decide what to do
data_line["boost_on"] = 0
data_line["heat12_on"] = 0
data_line["humidity_on"] = 0
data_line["venting_on"] = 0
data_line["turning_direction"] = 0

#set outputs

ts = time.time()

while (ts+10.0)> time.time():
    #use this dead time for uploading
    #connect to wifi
    #upload data to google sheets
    time.sleep(0.01)



