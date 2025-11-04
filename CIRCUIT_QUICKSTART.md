# 🚀 Cisco CircuIT API - Quick Start Guide

Fast track to testing your CircuIT API access.

---

## 📋 **What You Need**

Before running the test, you need:

1. ✅ **Client ID** (from CircuIT API team)
2. ✅ **Client Secret** (from CircuIT API team)
3. ✅ **App Key** (from CircuIT API team)

**Don't have these yet?** → See `CIRCUIT_PREREQUISITES.md` for how to get access.

---

## ⚡ **Quick Test (3 Steps)**

### **Step 1: Create Configuration File**

```bash
cd /Users/anmeka/PR-REVIEW-Local-Model

# Copy the example config
cp circuit_config.example.sh circuit_config.sh

# Edit with your credentials
nano circuit_config.sh
```

Add your credentials:
```bash
export CISCO_CLIENT_ID='your_actual_client_id'
export CISCO_CLIENT_SECRET='your_actual_client_secret'
export CISCO_APP_KEY='your_actual_app_key'
```

Save and exit (Ctrl+X, Y, Enter)

### **Step 2: Run the Test**

```bash
./test_circuit.sh
```

### **Step 3: Review Results**

The test will check:
- ✅ **Credentials**: Format validation
- ✅ **Network**: Can reach Cisco APIs
- ✅ **Authentication**: Can get OAuth2 token
- ✅ **API Access**: Can make API calls
- ✅ **Models**: Which models you can use

---

## 📊 **What the Test Does**

### **Test 1: Credentials Check**
Verifies you've set all required credentials.

### **Test 2: Network Connectivity**
Checks if you can reach:
- `https://id.cisco.com` (Okta)
- `https://chat-ai.cisco.com` (CircuIT API)

### **Test 3: OAuth2 Token**
Attempts to get an access token using your credentials.

### **Test 4: API Call Test**
Makes a simple API call to verify everything works.

### **Test 5: Model Availability**
Tests which models you have access to:
- gpt-4o-mini (free tier)
- gpt-4o (free tier)
- gpt-4.1 (free tier, 1M context)

---

## ✅ **Success Output Example**

```
🚀 CISCO CIRCUIT API ACCESS TEST
======================================================================
Started: 2025-11-03 10:30:00

======================================================================
STEP 1: Verifying Credentials Format
======================================================================
✅ Client ID: abc123def456...
✅ Client Secret: xyz789uvw012...
✅ App Key: myapp-pr-review-001

✅ All credentials provided!

======================================================================
STEP 2: Testing Network Connectivity
======================================================================
✅ Okta Token Service: Reachable (200)
✅ CircuIT API: Reachable (200)

======================================================================
STEP 3: Obtaining OAuth2 Access Token
======================================================================
📤 Requesting access token from Okta...
✅ Access token obtained successfully!
   Token preview: eyJhbGciOiJSUzI1NiIsInR5cCI6...
   Expires in: 3600 seconds (~60 minutes)

======================================================================
STEP 4: Testing API Call (Model: gpt-4o-mini)
======================================================================
📤 Sending test request to gpt-4o-mini...
✅ API call successful!
   Response: CircuIT API test successful!
   Tokens used: 25 (prompt: 15, completion: 10)

======================================================================
STEP 5: Testing Available Models
======================================================================
Testing which models you have access to...

Testing gpt-4o-mini (Fast, efficient, free tier)...
  ✅ gpt-4o-mini is available!

Testing gpt-4o (Powerful, free tier)...
  ✅ gpt-4o is available!

Testing gpt-4.1 (Latest, 1M token context, free tier)...
  ✅ gpt-4.1 is available!

======================================================================
MODEL AVAILABILITY SUMMARY
======================================================================
gpt-4o-mini          ✅ Available         Fast, efficient, free tier
gpt-4o               ✅ Available         Powerful, free tier
gpt-4.1              ✅ Available         Latest, 1M token context, free tier

✅ You have access to 3/3 tested models

======================================================================
📊 FINAL TEST SUMMARY
======================================================================
CREDENTIALS          ✅ PASS
NETWORK              ✅ PASS
TOKEN                ✅ PASS
API_CALL             ✅ PASS
MODELS               ✅ PASS
======================================================================
🎉 SUCCESS! Your CircuIT API access is fully configured!

You can now:
  • Use CircuIT models for PR reviews
  • Integrate with multi-model review system
  • Build production automation
======================================================================
```

---

## ❌ **Troubleshooting Common Issues**

### **Issue: "Client ID not set or still placeholder"**

**Solution:** Edit `circuit_config.sh` with your actual credentials.

```bash
nano circuit_config.sh
# Replace placeholders with your actual credentials
```

---

### **Issue: "Not reachable" errors**

**Problem:** Can't reach Cisco APIs

**Solutions:**
1. ✅ Connect to Cisco VPN (if working remotely)
2. ✅ Check your internet connection
3. ✅ Verify you're on Cisco network or VPN

---

### **Issue: "Failed to obtain token" (Status 401)**

**Problem:** Invalid credentials

**Solutions:**
1. ✅ Double-check your Client ID and Client Secret
2. ✅ Make sure there are no extra spaces or quotes
3. ✅ Verify credentials haven't expired
4. ✅ Request new credentials if needed

---

### **Issue: "Failed to obtain token" (Status 403)**

**Problem:** No API access

**Solutions:**
1. ✅ Verify your access request was approved
2. ✅ Contact CircuIT API team to confirm access
3. ✅ Check if your account has been activated

---

### **Issue: "API call failed" (Status 404)**

**Problem:** Model not found

**Solutions:**
1. ✅ Check if the model name is correct
2. ✅ Verify you have access to that specific model
3. ✅ Try a different model (gpt-4o-mini usually works)

---

### **Issue: Models showing "Not available"**

**Problem:** Limited access to models

**Solutions:**
1. ✅ You may only have access to certain models
2. ✅ Request access to additional models if needed
3. ✅ Start with free-tier models (gpt-4o-mini, gpt-4o)

---

## 🔄 **Running Tests Again**

Tests can be run multiple times:

```bash
# Quick test
./test_circuit.sh

# Or directly
python3 test_circuit_access.py

# With config loaded
source circuit_config.sh
python3 test_circuit_access.py
```

---

## 📝 **What to Do After Successful Test**

Once your test passes:

### ✅ **Next Steps:**

1. **Save your credentials securely**
   - Keep `circuit_config.sh` safe
   - Never commit it to git (already in .gitignore)

2. **Document which models you have access to**
   - Note from Test 5 which models worked

3. **Proceed to multi-model PR review**
   - Ready to build the multi-model review system
   - Can combine CircuIT models with local Phi-4

4. **Set up monitoring**
   - Track your API usage
   - Monitor token consumption

---

## 🆘 **Still Having Issues?**

### **Option 1: Check Prerequisites**
Read `CIRCUIT_PREREQUISITES.md` for detailed requirements.

### **Option 2: Contact Support**
- **WebEx**: Chat AI API support space
- **Email**: Provided in your approval notification
- **Colleagues**: Ask teammates who use the API

### **Option 3: Re-request Access**
If all else fails, submit a new access request with:
- Detailed use case description
- Expected API usage
- Business justification

---

## 📚 **Related Files**

- `CIRCUIT_PREREQUISITES.md` - How to get API access
- `test_circuit_access.py` - Test script (Python)
- `test_circuit.sh` - Test runner (Bash)
- `circuit_config.example.sh` - Config template
- `circuit_config.sh` - Your config (create from example)

---

## 🎯 **Summary**

**3 Simple Steps:**
1. Get credentials from CircuIT API team
2. Add them to `circuit_config.sh`
3. Run `./test_circuit.sh`

**That's it!** 🎉

---

**Ready to test?** Follow Step 1-3 above and you'll know in minutes if everything works!

