import os
from mailjet_rest import Client
from dotenv import load_dotenv

load_dotenv()

MAILJET_API_KEY = os.getenv('MAILJET_API_KEY')
MAILJET_API_SECRET = os.getenv('MAILJET_API_SECRET')
SENDER_EMAIL = os.getenv('SENDER_EMAIL', 'tinkamanyire.gilbert@student.utamu.ac.ug')
SENDER_NAME = os.getenv('SENDER_NAME', 'AgroAgent Uganda')

def send_email(to_email, subject, html_content, text_content=""):
    """
    Sends an email using Mailjet API.
    """
    if not MAILJET_API_KEY or not MAILJET_API_SECRET:
        print("Mailjet API keys not found in environment variables.")
        return False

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
    
    try:
        result = mailjet.send.create(data=data)
        if result.status_code == 200:
            print(f"Email sent successfully to {to_email}")
            return True
        else:
            print(f"Failed to send email. Status: {result.status_code}, Response: {result.json()}")
            return False
    except Exception as e:
        print(f"Error sending email: {str(e)}")
        return False
