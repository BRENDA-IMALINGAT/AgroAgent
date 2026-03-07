import os
import smtplib
import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

try:
    from mailjet_rest import Client
    MAILJET_AVAILABLE = True
except ImportError:
    MAILJET_AVAILABLE = False

from dotenv import load_dotenv

load_dotenv()

# Try multiple email provider configurations
MAILJET_API_KEY = os.getenv('MAILJET_API_KEY')
MAILJET_API_SECRET = os.getenv('MAILJET_API_SECRET')

# SMTP Configuration (fallback for real email sending)
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
SMTP_USERNAME = os.getenv('SMTP_USERNAME')  
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')

SENDER_EMAIL = os.getenv('SENDER_EMAIL', 'agroagent.uganda@gmail.com')
SENDER_NAME = os.getenv('SENDER_NAME', 'AgroAgent Uganda')

def send_email(to_email, subject, html_content, text_content=""):
    """
    Sends an email using Mailjet API or SMTP as fallback.
    """
    # Try Mailjet first if available and configured
    if MAILJET_AVAILABLE and MAILJET_API_KEY and MAILJET_API_SECRET:
        return _send_via_mailjet(to_email, subject, html_content, text_content)
    
    # Fallback to SMTP for testing (requires Gmail app password or other SMTP provider)
    if SMTP_USERNAME and SMTP_PASSWORD:
        return _send_via_smtp(to_email, subject, html_content, text_content)
    
    # For demo purposes: send to a webhook or file instead of simulating
    print(f"🚨 REAL EMAIL REQUIRED: Configure SMTP or Mailjet credentials to send to {to_email}")
    print(f"📧 Subject: {subject}")
    print(f"📝 Content Preview: {text_content[:100]}...")
    
    # Save email to file for inspection
    try:
        with open("sent_emails_log.txt", "a", encoding="utf-8") as f:
            f.write(f"\n{'='*50}\n")
            f.write(f"TO: {to_email}\n")
            f.write(f"SUBJECT: {subject}\n") 
            f.write(f"SENT: {str(datetime.datetime.now())}\n")
            f.write(f"CONTENT:\n{html_content}\n")
            f.write(f"{'='*50}\n")
        print(f"✅ Email logged to sent_emails_log.txt for manual sending")
        return True
    except Exception as e:
        print(f"❌ Failed to log email: {e}")
        return False


def _send_via_mailjet(to_email, subject, html_content, text_content):
    """Send email via Mailjet API"""
    try:
        mailjet = Client(auth=(MAILJET_API_KEY, MAILJET_API_SECRET), version='v3.1')
        
        data = {
            'Messages': [
                {
                    "From": {
                        "Email": SENDER_EMAIL,
                        "Name": SENDER_NAME
                    },
                    "To": [
                        {
                            "Email": to_email,
                            "Name": to_email.split('@')[0]
                        }
                    ],
                    "Subject": subject,
                    "TextPart": text_content,
                    "HTMLPart": html_content
                }
            ]
        }
        
        result = mailjet.send.create(data=data)
        
        if result.status_code == 200:
            print(f"✅ Email sent via Mailjet to {to_email}")
            return True
        else:
            print(f"❌ Mailjet error {result.status_code}: {result.json()}")
            return False
            
    except Exception as e:
        print(f"❌ Mailjet error: {e}")
        return False


def _send_via_smtp(to_email, subject, html_content, text_content):
    """Send email via SMTP (Gmail, Outlook, etc.)"""
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = f"{SENDER_NAME} <{SMTP_USERNAME}>"
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add text and HTML parts
        if text_content:
            part1 = MIMEText(text_content, 'plain', 'utf-8')
            msg.attach(part1)
            
        if html_content:
            part2 = MIMEText(html_content, 'html', 'utf-8')
            msg.attach(part2)
        
        # Connect to SMTP server and send
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()  # Enable encryption
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
            server.send_message(msg)
            
        print(f"✅ Email sent via SMTP to {to_email}")
        return True
        
    except Exception as e:
        print(f"❌ SMTP error: {e}")
        return False
