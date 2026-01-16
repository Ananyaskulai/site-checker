import smtplib
from email.mime.text import MIMEText

def send_email_alert(sender_email, sender_password, receiver_email, subject, body):
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = sender_email
        msg["To"] = receiver_email

        print(f"📧 Sending email from {sender_email} to {receiver_email}...")

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.ehlo()
            server.login(sender_email, sender_password)
            server.send_message(msg)

        print("✅ Email sent successfully.")

    except smtplib.SMTPAuthenticationError as e:
        print("❌ SMTP Authentication Error: Check your Gmail credentials or App Password.")
        print("👉 Tip: If you're using Gmail with 2FA, generate an App Password:")
        print("🔗 https://myaccount.google.com/apppasswords")
        print(e)

    except smtplib.SMTPException as e:
        print(f"❌ SMTP error occurred: {e}")

    except Exception as ex:
        print(f"❌ Unexpected error occurred: {ex}")
