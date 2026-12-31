#send data to google sheet 
#this is kind of like the pass word, don't share this in git becaue then anyone can push in data and confuse it. 
#https://script.google.com/macros/s/AKfycbyqu5chA2mCKNOLyvE7O4fVzgOeNxAQXtv1JZJWieEmiQoh1Q7NZQ65s1ttQd5eWe8kuw/exec
WEB_APP_URL = "https://script.google.com/macros/s/AKfycbyqu5chA2mCKNOLyvE7O4fVzgOeNxAQXtv1JZJWieEmiQoh1Q7NZQ65s1ttQd5eWe8kuw/exec"



# ~ import network
import urequests
import time

# ~ SSID = "YOUR_WIFI_SSID"
# ~ PASSWORD = "YOUR_WIFI_PASSWORD"
# ~ WEB_APP_URL = "YOUR_GOOGLE_APPS_SCRIPT_URL"

# ~ wlan = network.WLAN(network.STA_IF)
# ~ wlan.active(True)
# ~ wlan.connect(SSID, PASSWORD)

# ~ while not wlan.isconnected():
    # ~ time.sleep(1)

print("Connected to Wi-Fi")

# Example sensor values
timestamp = time.time()
t1 = 23.5
t2 = 33
humidity = 48.2

url = f"{WEB_APP_URL}?val1={timestamp}&val2={t1}&val={t2}&val={humidity}"
response = urequests.get(url)
print(response.text)
response.close()
