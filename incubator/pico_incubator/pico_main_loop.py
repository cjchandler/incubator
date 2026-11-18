#full pico control loop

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



