"""
Sends email via Gmail SMTP using an App Password.
Setup: Google Account → Security → 2-Step Verification → App Passwords → generate one.
Set env var: GMAIL_APP_PASSWORD=your_16_char_app_password
"""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from config.settings import GMAIL_USER, GMAIL_PASSWORD


def send_digest(subject: str, html_body: str, to: str = None) -> bool:
    to = to or GMAIL_USER
    if not GMAIL_PASSWORD:
        print("[Email] GMAIL_APP_PASSWORD not set. Skipping send.")
        return False
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = GMAIL_USER
        msg["To"]      = to
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_USER, GMAIL_PASSWORD)
            server.sendmail(GMAIL_USER, to, msg.as_string())

        print(f"[Email] Sent '{subject}' to {to}")
        return True
    except Exception as e:
        print(f"[Email] Failed: {e}")
        return False
