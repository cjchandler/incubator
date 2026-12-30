#test app email
 

from email.message import EmailMessage
import smtplib
import ssl


path = "/home/cjchandler/Desktop/googleappcode.txt"
app_password = " "  
with open(path, 'r', encoding='utf-8') as f:
	app_password = f.read()
	app_password = app_password.rstrip('\r\n')

path = "/home/cjchandler/Desktop/alarmreceiveremail.txt"
receiver_email = " "  
with open(path, 'r', encoding='utf-8') as f:
	receiver_email = f.read()
	receiver_email = receiver_email.rstrip('\r\n')
                    


sender_email = "chandlerincubator1@gmail.com"


# Create the email
msg = EmailMessage()
msg["Subject"] = "Automated Email from Python"
msg["From"] = sender_email
msg["To"] = receiver_email
msg.set_content("Hello! This email was sent using Python.")

# Send securely via Gmail's SMTP server
context = ssl.create_default_context()
with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
  server.login(sender_email, app_password)
  server.send_message(msg)

print("Email sent successfully!")
