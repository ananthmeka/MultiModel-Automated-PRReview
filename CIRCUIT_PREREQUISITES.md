# 🔑 Cisco CircuIT API - Prerequisites & Access Guide

Complete guide to getting access to Cisco's CircuIT Chat AI API.

---

## 📋 **Prerequisites Checklist**

Before you can use the CircuIT API, you need:

### ✅ **1. Cisco Employee Status**
- Must be a Cisco employee or contractor
- Must have a valid Cisco email address

### ✅ **2. Okta Credentials (Client ID & Client Secret)**
- These are OAuth2 credentials for authentication
- Used to generate access tokens

### ✅ **3. Application Key (AppKey)**
- Unique identifier for your application
- Used to track API usage

### ✅ **4. Network Access**
- Access to Cisco internal network (VPN if remote)
- Ability to reach `https://chat-ai.cisco.com`
- Ability to reach `https://id.cisco.com` (Okta)

---

## 🚀 **Step-by-Step: How to Get Access**

### **Step 1: Request API Access**

You need to fill out the **API Request Form**. There are typically two ways:

#### **Option A: WebEx Space (Recommended)**
1. Join the **Chat AI API WebEx Space**
2. Look for pinned messages or ask the team
3. They'll provide you with an API request form link

#### **Option B: Internal Portal**
1. Go to the CircuIT API portal (internal Cisco link)
2. Look for "Request Access" or "Get Started"
3. Fill out the request form

**What to include in your request:**
- **Purpose**: "PR Code Review Automation"
- **Use Case**: "Automated code review for pull requests in ndi/aci-telemetry"
- **Expected Usage**: "~100 API calls per day"
- **Models Needed**: "gpt-4.1, gpt-4o, gpt-4o-mini" (free tier models)

### **Step 2: Wait for Approval**

- Typical turnaround: **1-3 business days**
- You'll receive an **Information Card** with:
  - ✅ Client ID
  - ✅ Client Secret
  - ✅ AppKey
  - ✅ Access instructions

### **Step 3: Store Credentials Securely**

Once you receive your credentials:

```bash
# Never commit these to git!
export CISCO_CLIENT_ID='your_client_id_here'
export CISCO_CLIENT_SECRET='your_client_secret_here'
export CISCO_APP_KEY='your_app_key_here'
```

---

## 🔍 **How to Find the Request Form**

### **Method 1: WebEx Space**
1. Open WebEx Teams
2. Search for: **"Chat AI API"** or **"CircuIT API"**
3. Join the space
4. Look for pinned messages with the request form

### **Method 2: Ask Your Manager/Team**
- Your team lead may already have access
- They can guide you to the right request form
- Or they can request on your behalf

### **Method 3: Cisco Internal Portal**
- Search Cisco's internal wiki/portal for "CircuIT"
- Look for "Chat AI API Documentation"
- Should have a "Request Access" section

---

## 📧 **What the Information Card Looks Like**

When approved, you'll receive something like this:

```
==============================================
CircuIT API Access Credentials
==============================================

Client ID:     abc123def456...
Client Secret: xyz789uvw012...
App Key:       myapp-pr-review-001

API Endpoint:  https://chat-ai.cisco.com/openai/deployments/

Available Models:
- gpt-4.1 (1M tokens) - Free Tier ✅
- gpt-4o-mini - Free Tier ✅
- gpt-4o - Free Tier ✅

Documentation: [link to internal docs]
Support: [WebEx space link]
==============================================
```

---

## ⚠️ **Important Notes**

### **Access Token Expiry**
- Access tokens expire **every 1 hour**
- Your code must refresh tokens automatically
- Don't hardcode tokens - always generate them fresh

### **Free Tier Restrictions**
- **gpt-4.1**: 120K tokens (free), 1M tokens (pay-as-you-use)
- **gpt-4o-mini**: 120K tokens (free)
- **gpt-4o**: 120K tokens (free)
- Check your usage limits with the API team

### **Rate Limits**
- Ask about rate limits in your request
- Typical: 60 requests/minute
- May vary by model

---

## 🆘 **Troubleshooting Access Issues**

### **"I can't find the request form"**
- Email: Ask the Chat AI API team via WebEx
- Alternative: Contact your IT department
- Last resort: Ask your manager for guidance

### **"My request was denied"**
- Provide more details about your use case
- Explain business value (automated code review = faster development)
- Request only free-tier models initially

### **"I haven't received credentials after 3 days"**
- Check your Cisco email (including spam)
- Ping the WebEx space
- Follow up on your request

---

## 📊 **What You'll Be Able to Do**

Once you have access:

✅ Generate access tokens via OAuth2  
✅ Call any available model (subject to your tier)  
✅ Unlimited calls within rate limits (free tier)  
✅ Use for automated PR reviews  
✅ Integrate with CI/CD pipelines  

---

## 🔗 **Useful Links** (Cisco Internal)

- **API Documentation**: Search "CircuIT API" on Cisco internal wiki
- **Support**: Chat AI API WebEx Space
- **Status Page**: Check if API is operational
- **Usage Dashboard**: Monitor your API usage

---

## 📞 **Need Help?**

1. **WebEx Space**: Chat AI API support team
2. **Email**: (provided in your approval notification)
3. **Slack/WebEx**: Ask colleagues who use the API
4. **This Guide**: Share with teammates who need access

---

**Next Steps:** Once you have credentials, proceed to test your access using the test scripts provided.

