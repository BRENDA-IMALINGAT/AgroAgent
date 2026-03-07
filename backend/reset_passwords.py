import requests
import json

emails = [
    "gilbertinkamanyire@gmail.com",
    "missardent1@gmail.com", 
    "imalingatbrenda2023@gmail.com"
]

temp_password = "AgroAgent2026!"

for email in emails:
    try:
        response = requests.post(
            "http://localhost:8081/api/auth/reset-password-direct",
            json={"email": email, "new_password": temp_password},
            timeout=5
        )
        result = response.json()
        print(f"✓ {email}: {result.get('message', 'Success')}")
    except Exception as e:
        print(f"✗ {email}: {str(e)}")

print(f"\nAll accounts can now login with password: {temp_password}")
