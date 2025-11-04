# 🎯 Complete Guide: Getting Cisco CircuIT API Access

**Your path to CircuIT API access in 4 simple phases**

---

## 📍 **Where You Are Now**

You want to:
1. ✅ Get access to Cisco's CircuIT API
2. ✅ Test that access works
3. ✅ Build multi-model PR review system

---

## 🗺️ **Complete Roadmap**

### **Phase 1: Request Access** → `CIRCUIT_PREREQUISITES.md`
### **Phase 2: Test Access** → `CIRCUIT_QUICKSTART.md`
### **Phase 3: Multi-Model Review** → (Coming next)
### **Phase 4: Production Deployment** → (Coming next)

---

## 📋 **Phase 1: Request CircuIT API Access**

### **What You Need to Do:**

#### **Step 1: Find the Request Form**

**Option A - WebEx Space (Recommended):**
```
1. Open WebEx Teams
2. Search for: "Chat AI API" or "CircuIT"
3. Join the space
4. Look for pinned message with request form
5. Fill out the form
```

**Option B - Ask Your Team:**
```
1. Ask your manager or tech lead
2. Ask colleagues who use AI APIs
3. They can point you to the right form
```

**Option C - Internal Portal:**
```
1. Search Cisco wiki for "CircuIT API"
2. Look for "Get Started" or "Request Access"
3. Follow the onboarding process
```

#### **Step 2: Fill Out Request Form**

**Information to provide:**
```
Purpose:           PR Code Review Automation
Use Case:          Automated code review for ndi/aci-telemetry
Expected Usage:    ~100-200 API calls per day
Models Needed:     gpt-4.1, gpt-4o, gpt-4o-mini (free tier)
Team/Project:      [Your team name]
Business Value:    Faster PR reviews, improved code quality
```

#### **Step 3: Wait for Approval**

**Timeline:** 1-3 business days

**What You'll Receive:**
- 📧 Email with approval notification
- 📄 Information card with credentials:
  - Client ID
  - Client Secret
  - App Key
- 📚 Links to documentation and support

#### **Step 4: Store Credentials Securely**

Once you receive them:
```bash
# NEVER commit these to git!
# NEVER share them publicly!
# Store them securely
```

---

## 🧪 **Phase 2: Test Your Access**

### **Quick Test (5 minutes):**

```bash
cd /Users/anmeka/PR-REVIEW-Local-Model

# Create config file
cp circuit_config.example.sh circuit_config.sh

# Edit with your credentials (received in Phase 1)
nano circuit_config.sh

# Add:
export CISCO_CLIENT_ID='your_actual_client_id'
export CISCO_CLIENT_SECRET='your_actual_client_secret'
export CISCO_APP_KEY='your_actual_app_key'

# Run test
./test_circuit.sh
```

### **What the Test Checks:**

✅ **Credentials** - Format validation  
✅ **Network** - Can reach Cisco APIs  
✅ **Authentication** - OAuth2 token generation  
✅ **API Access** - Successful API calls  
✅ **Models** - Which models you can use  

### **Expected Result:**

```
🎉 SUCCESS! Your CircuIT API access is fully configured!

You can now:
  • Use CircuIT models for PR reviews
  • Integrate with multi-model review system
  • Build production automation
```

**Full details:** See `CIRCUIT_QUICKSTART.md`

---

## 🚀 **Phase 3: Multi-Model PR Review (Next Step)**

Once your CircuIT access test passes, you can:

### **What You'll Build:**

```
┌─────────────────────────────────────────────┐
│         GitHub PR (ndi/aci-telemetry)       │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│          PR Review Orchestrator             │
│   (Fetches PR, coordinates reviews)         │
└────┬───────────┬────────────┬───────────────┘
     │           │            │
     ▼           ▼            ▼
┌─────────┐ ┌─────────┐ ┌─────────┐
│ Phi-4   │ │ GPT-4.1 │ │ GPT-4o  │
│ (Local) │ │(CircuIT)│ │(CircuIT)│
└────┬────┘ └────┬────┘ └────┬────┘
     │           │            │
     └───────────┴────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│        Review Aggregator & Summarizer       │
│     (Combines all reviews into one)         │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│       Post to GitHub PR as Comment          │
└─────────────────────────────────────────────┘
```

### **Benefits:**

✅ **Multiple Perspectives** - 3 different models review each PR  
✅ **Better Coverage** - Catches more issues  
✅ **Confidence** - Consensus validation  
✅ **Balanced** - Local (fast) + Cloud (powerful)  

---

## 📊 **Current Status Checklist**

Track your progress:

### **Phase 1: Request Access**
- [ ] Found the CircuIT API request form
- [ ] Submitted access request
- [ ] Received approval email
- [ ] Got Client ID, Client Secret, App Key

### **Phase 2: Test Access**
- [ ] Created `circuit_config.sh`
- [ ] Added credentials to config
- [ ] Ran `./test_circuit.sh`
- [ ] All tests passed ✅

### **Phase 3: Multi-Model Review**
- [ ] Understand the architecture
- [ ] Build multi-model orchestrator
- [ ] Test with sample PRs
- [ ] Deploy to production

---

## 🎓 **FAQ**

### **Q: How long does access request take?**
A: Typically 1-3 business days. Follow up if no response after 3 days.

### **Q: Which models should I request?**
A: Start with free-tier models:
- gpt-4.1 (1M context, best for large PRs)
- gpt-4o (balanced power/speed)
- gpt-4o-mini (fastest, good for quick reviews)

### **Q: What if my test fails?**
A: See `CIRCUIT_QUICKSTART.md` troubleshooting section. Common issues:
- Not on VPN (if remote)
- Wrong credentials
- Access not yet activated

### **Q: Can I use this for production?**
A: Yes! That's the goal. Start with testing, then scale up.

### **Q: How much does it cost?**
A: Free tier models (gpt-4o-mini, gpt-4o, gpt-4.1 with limits) are free within quota. Check with CircuIT team for your limits.

### **Q: What are the rate limits?**
A: Typically ~60 requests/minute. Varies by your tier. Ask CircuIT team for specifics.

---

## 🔗 **Quick Links**

| Document | Purpose |
|----------|---------|
| `CIRCUIT_PREREQUISITES.md` | Detailed prerequisites & how to get access |
| `CIRCUIT_QUICKSTART.md` | Fast test guide once you have credentials |
| `test_circuit.sh` | Script to test your access |
| `circuit_config.example.sh` | Config template |
| `YOUR_CONFIG.md` | Your GitHub Enterprise config |
| `README.md` | Main project documentation |

---

## 📞 **Need Help?**

### **For CircuIT Access Issues:**
- WebEx: Chat AI API support space
- Email: From your approval notification
- Colleagues: Ask teammates with API access

### **For This Project:**
- Review documentation in this directory
- Check troubleshooting sections
- Ask your team lead

---

## ✅ **What to Do RIGHT NOW**

### **If you DON'T have CircuIT credentials yet:**

1. **Read:** `CIRCUIT_PREREQUISITES.md`
2. **Do:** Find and fill out the access request form
3. **Wait:** 1-3 days for approval
4. **Then:** Come back to Phase 2

### **If you HAVE CircuIT credentials:**

1. **Do:** Create `circuit_config.sh` with your credentials
2. **Run:** `./test_circuit.sh`
3. **Verify:** All tests pass
4. **Next:** Ready for multi-model PR review system!

---

## 🎯 **TL;DR**

**Two Paths:**

**Path A (Don't have access):**
```
Request Access → Wait → Receive Credentials → Test → Build
     ↑ YOU ARE HERE
```

**Path B (Have access):**
```
Add Credentials → Test → Build Multi-Model System
     ↑ YOU ARE HERE
```

---

**Your next file to read:** 
- No credentials? → `CIRCUIT_PREREQUISITES.md`
- Have credentials? → `CIRCUIT_QUICKSTART.md`

**Let's get started! 🚀**

