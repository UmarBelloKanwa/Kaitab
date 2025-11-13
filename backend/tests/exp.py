import smtplib, ssl

context = ssl.create_default_context()
with smtplib.SMTP_SSL("smtp.zoho.com", 465, context=context) as server:
    server.set_debuglevel(1)  # <-- shows server communication
    server.login("no-reply@feedple.com", "CaC3HGkJnjm9")
    print("Connected successfully")
