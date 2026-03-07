# 📧 Real Email Setup Guide for AgroAgent

## Problem: Emails Are Being Simulated
Currently, when you add buyers and the AI contacts them, emails are **simulated** (logged to file) instead of actually being sent.

## Solution: Configure Real Email Service

You have **2 options** to send real emails to your buyers:

---

## ✅ Option 1: Gmail SMTP (Recommended for Testing)

### Step 1: Enable 2-Factor Authentication on Gmail

1. Go to your Google Account settings
2. Enable 2-Factor Authentication

### Step 2: Generate App Password
1. Go to https://myaccount.google.com/apppasswords
2. Select "Mail" and "Windows Computer"
3. Click "Generate"
4. **Copy the 16-character password** (e.g., `abcd efgh ijkl mnop`)

###Step 3: Update `.env` File
Create or edit `backend/.env` file:

```env
# Gmail SMTP Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_16_char_app_password_here

SENDER_EMAIL=your_email@gmail.com
SENDER_NAME=AgroAgent Uganda - AI Broker
```

### Step 4: Restart Server
```bash
cd backend
python test_broker_server.py
```

**✅ Now when you add buyers and start negotiations, REAL emails will be sent!**

---

## ✅ Option 2: Mailjet API (Recommended for Production)

### Step 1: Create Free Mailjet Account
1. Go to https://www.mailjet.com/
2. Sign up for free account (200 emails/day free)
3. Verify your email address

### Step 2: Get API Keys
1. Go to Account Settings → API Key Management
2. Copy your **API Key** and **Secret Key**

### Step 3: Update `.env` File
Create or edit `backend/.env` file:

```env
# Mailjet Configuration
MAILJET_API_KEY=your_mailjet_api_key_here
MAILJET_API_SECRET=your_mailjet_secret_key_here

SENDER_EMAIL=your_verified_email@domain.com
SENDER_NAME=AgroAgent Uganda - AI Broker
```

### Step 4: Restart Server
```bash
cd backend
python test_broker_server.py
```

---

## 🧪 Test Real Email System

### 1. Add a Test Buyer
- Email yourself: `your_email@gmail.com`
- Add as buyer contact in the broker interface

### 2. Start Negotiation
- Enter crop details
- Click "🤖 Start AI Negotiation"
- **Check your email inbox!**

### 3. Buyer Responds
- Open email you received
- Click "💰 Submit Offer Online" button
- Fill out response form
- Submit

### 4. Check Responses in AgroAgent
- Click "🔄 Refresh Responses" button
- See real buyer offers displayed!

---

## 📋 Current Email Logging (Fallback)

Until you configure SMTP/Mailjet, emails are logged to:
```
backend/sent_emails_log.txt
```

You can manually copy the email content and send to buyers, or just set up real email sending using the instructions above.

---

## 🔍 Troubleshooting

### Gmail says "Less secure app access"
- Use App Password (Step 2 above), NOT your regular Gmail password

### Mailjet emails not sending
- Verify your sender email address in Mailjet dashboard
- Check API keys are correct

### Port 587 blocked by firewall
- Try SMTP_PORT=465 (SSL) instead

### "Email sent successfully" but buyer didn't receive
- Check spam folder
- Verify buyer email address is correct
- Check email service logs

---

## ✅ What Happens After Setup

1. **Farmer adds buyer contact** → Stored in system ✅
2. **AI starts negotiation** → REAL email sent to buyer 📧
3. **Buyer receives professional email** with:
   - Crop details
   - Farmer contact info
   - Online response form link
4. **Buyer clicks response link** → Fills out offer form 💰
5. **Farmer sees real offers** → Accepts best deal 🎉
6. **Smart Contract initiated** → Secure blockchain transaction 🔗

---

## 🚀 Ready to Go!

Choose Option 1 (Gmail) or Option 2 (Mailjet) above, follow the steps, and your buyers will receive **REAL EMAILS** immediately!

**Current Status**: ⚠️ Emails are simulated (logged to file)  
**After Setup**: ✅ Emails are sent to real buyers via SMTP/Mailjet

---

Need help? The email system will automatically:
- Try Mailjet first (if configured)
- Fall back to SMTP (if configured)
- Log to file (if neither configured)

Just set up ONE of the options above and you're good to go! 🎯
