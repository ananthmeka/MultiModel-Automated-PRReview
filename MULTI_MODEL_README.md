# 🤖 Multi-Model PR Review System

Complete AI-powered PR review system using multiple models (PHI-4 + Cursor Agent + CircuIT) with intelligent summarization.

---

## 🎯 What This Does

Reviews your Pull Requests using **multiple AI models** and provides a **unified, comprehensive review**:

```
┌─────────────────────────────────────┐
│      GitHub PR (ndi/aci-telemetry)  │
└───────────────┬─────────────────────┘
                │
                ▼
┌────────────────────────────────────────────────────┐
│        Multi-Model Review Orchestrator             │
└────┬──────────────┬──────────────┬─────────────────┘
     │              │              │           │
     ▼              ▼              ▼           ▼
┌────────┐    ┌──────────┐  ┌───────────┐ ┌─────────┐
│ PHI-4  │    │  Cursor  │  │gpt-4o-mini│ │gpt-4.1  │
│(Local) │    │  Agent   │  │ (CircuIT) │ │(CircuIT)│
│        │    │(Claude)  │  │           │ │         │
└────┬───┘    └─────┬────┘  └─────┬─────┘ └────┬────┘
     │              │              │           │
     └──────────────┴──────────────┴───────────┘
                           │
                           ▼
              ┌─────────────────────────┐
              │  AI-Powered Summarizer  │
              │   (Unifies all reviews) │
              └────────────┬────────────┘
                           │
                           ▼
          ┌────────────────┴───────────────────┐
          │     Post-Processing Options        │
          │  • Save to file                    │
          │  • Display in UI                   │
          │  • Send email                      │
          │  • Post to GitHub PR               │
          └────────────────────────────────────┘
```

---

## ✨ Features

### **Multi-Model Review**
- ✅ **PHI-4** (Local) - Fast, no API costs
- ✅ **Cursor Agent** (Claude Sonnet 4.5) - Expert-level analysis ⭐ NEW!
- ✅ **gpt-4.1** (CircuIT) - Deep analysis, 1M token context
- ✅ **gpt-4o-mini** (CircuIT) - Quick validation
- ✅ Parallel review execution
- ✅ Intelligent consensus building

### **Operating Modes**
- 🔄 **Watch Mode** - Continuously monitors for PR updates
- ⚡ **SingleStep Mode** - Review PRs from last X minutes and exit

### **Post-Processing Options** (Multiple can be enabled!)
- 💾 **Save to File** - Store reviews in configured directory
- 🖥️ **Display UI** - Show formatted output in terminal
- 📧 **Send Email** - Notify PR owner, manager, or admins
- 💬 **Post to GitHub** - Add review as PR comment with "GenAI Code Review" tag

### **Smart Summarization**
- Synthesizes insights from all models
- Highlights consensus points
- Includes unique insights
- Resolves conflicts
- Provides confidence scoring

---

## 🚀 Quick Start

### **Prerequisites**

1. ✅ PHI-4 running via Ollama (optional but recommended)
2. ✅ Cursor Agent CLI (optional but recommended) - `npm install -g cursor-agent`
3. ✅ CircuIT API credentials
4. ✅ GitHub/GitHub Enterprise access
5. ✅ Python 3.8+

### **Setup (5 minutes)**

```bash
cd /Users/anmeka/PR-REVIEW-Local-Model

# 1. Install dependencies
pip3 install -r requirements.txt

# 2. Configure GitHub (if not already done)
cp config.example.sh config.sh
nano config.sh  # Add GitHub credentials

# 3. Configure CircuIT (if not already done)
cp circuit_config.example.sh circuit_config.sh
nano circuit_config.sh  # Add CircuIT credentials

# 4. Configure review settings
nano review_config.yaml  # Customize as needed

# 5. Run!
./run_multi_model_review.sh
```

---

## ⚙️ Configuration

### **Main Config: `review_config.yaml`**

```yaml
# Operating Mode
mode:
  type: "singlestep"  # or "watch"
  
  singlestep:
    lookback_minutes: 10  # Review PRs from last X minutes
  
  watch:
    poll_interval: 60  # Check every N seconds

# Models
local:
  enabled: true  # Enable PHI-4
  model: "phi4"

cursor_agent:
  enabled: true  # Enable Cursor AI Agent (Claude)
  timeout: 180

circuit:
  models:
    - name: "gpt-4.1"
      enabled: true
    - name: "gpt-4o-mini"
      enabled: true

# Summarizer
summarizer:
  model: "gpt-4.1"  # Options: "phi4", "cursor-agent", "gpt-4.1"

# Post-Processing
post_processing:
  save_to_file:
    enabled: true
    directory: "./pr_reviews"
  
  display_ui:
    enabled: true
  
  send_email:
    enabled: false  # Set to true when configured
    send_to_pr_owner: true
    tool_admin_emails: "admin@cisco.com"
  
  post_to_github:
    enabled: true
```

---

## 📖 Usage Examples

### **Example 1: SingleStep Mode (Default)**

Review PRs updated in the last 10 minutes:

```bash
./run_multi_model_review.sh
```

### **Example 2: Watch Mode**

Continuously monitor for PR updates:

1. Edit `review_config.yaml`:
```yaml
mode:
  type: "watch"
  watch:
    poll_interval: 60
```

2. Run:
```bash
./run_multi_model_review.sh
```

### **Example 3: Custom Lookback Time**

Review PRs from last 30 minutes:

1. Edit `review_config.yaml`:
```yaml
mode:
  singlestep:
    lookback_minutes: 30
```

2. Run:
```bash
./run_multi_model_review.sh
```

### **Example 4: Enable Email Notifications**

1. Edit `review_config.yaml`:
```yaml
post_processing:
  send_email:
    enabled: true
    smtp_server: "smtp.cisco.com"
    smtp_port: 587
    from_address: "pr-review-bot@cisco.com"
    send_to_pr_owner: true
    tool_admin_emails: "admin1@cisco.com,admin2@cisco.com"
```

2. Run normally

---

## 📊 What You'll See

### **Console Output**

```
================================================================================
🚀 MULTI-MODEL PR REVIEW SYSTEM
================================================================================
Mode: SINGLESTEP
Repository: ndi/aci-telemetry
Started: 2025-11-03 13:00:00
================================================================================

🔍 Checking model availability...
  ✅ PHI-4 (Local): Available
  ✅ Cursor AI Agent: Available
  ✅ CircuIT: Connected
  ✅ CircuIT gpt-4.1: Enabled
  ✅ CircuIT gpt-4o-mini: Enabled

⚡ SingleStep Mode: Processing PRs from last 10 minutes

📝 Found 1 PR(s) to review

================================================================================
Processing PR #123
================================================================================
📥 Fetching PR details...
  Title: Add new feature for telemetry
  Author: developer1
  Files: 5

🤖 Conducting multi-model review...
  🔄 PHI-4 reviewing...
    ✅ PHI-4 review completed
  🔄 Cursor AI Agent reviewing...
    ✅ Cursor AI Agent review completed
  🔄 gpt-4.1 reviewing...
    ✅ gpt-4.1 review completed
  🔄 gpt-4o-mini reviewing...
    ✅ gpt-4o-mini review completed
  ✅ 4/4 models completed successfully

📊 Summarizing reviews (using gpt-4.1)...
  ✅ Summary generated

📤 Post-processing...
  ✅ Saved to file
  ✅ Displayed in UI
  ✅ Posted to GitHub

================================================================================
📋 CODE REVIEW RESULTS - PR #123
================================================================================
Title: Add new feature for telemetry
Author: developer1
URL: https://aci-github.cisco.com/ndi/aci-telemetry/pull/123
Models Used: phi4, cursor-agent, gpt-4.1, gpt-4o-mini
Summarized by: gpt-4.1
================================================================================

## 🤖 GenAI Code Review

**Models Used:** phi4, cursor-agent, gpt-4.1, gpt-4o-mini
**Summarized by:** gpt-4.1

### Summary
This PR introduces a new telemetry feature...

### Consensus Findings
All four models identified:
1. Missing error handling in function xyz()
2. ...

[... full review ...]

================================================================================

✅ PR #123 processing completed

================================================================================
✅ SingleStep mode completed
================================================================================
```

### **Saved File Example**

Location: `./pr_reviews/PR_123_20250103_130045.md`

```markdown
# Code Review - PR #123

**Generated:** 2025-11-03 13:00:45

## PR Information
- **Title:** Add new feature for telemetry
- **Author:** developer1
- **URL:** https://aci-github.cisco.com/ndi/aci-telemetry/pull/123

## Review Details
- **Models Used:** phi4, cursor-agent, gpt-4.1, gpt-4o-mini
- **Summarized by:** gpt-4.1

---

## 🤖 GenAI Code Review
[... full unified review ...]
```

### **GitHub Comment**

The system posts a comment to the PR:

![GenAI Code Review Comment](screenshot_placeholder.png)

---

## 🎛️ Advanced Configuration

### **Customize Focus Areas**

Edit `review_config.yaml`:

```yaml
focus_areas:
  - "Security vulnerabilities"
  - "Performance optimization"
  - "Error handling"
  - "Code documentation"
```

### **Change Summarizer Model**

```yaml
summarizer:
  model: "phi4"  # Use local PHI-4 for summarization
  # or "cursor-agent" for Claude-powered summaries
  # or "gpt-4.1" for better quality
  # or "gpt-4o-mini" for faster summaries
```

### **Multiple Post-Processing**

Enable all options:

```yaml
post_processing:
  save_to_file:
    enabled: true
  display_ui:
    enabled: true
  send_email:
    enabled: true
  post_to_github:
    enabled: true
```

---

## 🔧 Troubleshooting

### **"PHI-4 not available"**

```bash
# Check Ollama
ollama list

# Install PHI-4 if missing
ollama pull phi4

# Start Ollama if not running
ollama serve
```

### **"Cursor AI Agent not available"**

```bash
# Install cursor-agent
npm install -g cursor-agent

# Test it
cursor-agent -p "Hello"
```

See [CURSOR_AGENT_SETUP.md](./CURSOR_AGENT_SETUP.md) for detailed setup.

### **"CircuIT authentication failed"**

```bash
# Test your credentials
./test_circuit.sh

# If expired, update circuit_config.sh with new credentials
```

### **"No PRs found to review"**

- Increase lookback time in config
- Check PR activity in your repository
- Verify GitHub credentials are correct

### **Email not sending**

- Check SMTP configuration
- Verify from_address is authorized
- Check recipient email addresses
- Review firewall/network settings

---

## 📁 File Structure

```
PR-REVIEW-Local-Model/
├── orchestrator.py              # Main orchestrator
├── multi_model_pr_reviewer.py   # Multi-model review engine
├── pr_handlers.py               # GitHub & post-processing
├── review_config.yaml           # Main configuration ⚙️
├── run_multi_model_review.sh    # Launcher script
├── requirements.txt             # Python dependencies
│
├── config.sh                    # GitHub credentials
├── circuit_config.sh            # CircuIT credentials
│
├── pr_reviews/                  # Saved review files
└── pr_review.log                # System logs
```

---

## 🎯 Best Practices

### **For Daily Use**

1. **Use SingleStep Mode** for manual reviews
2. **Enable file saving** to track reviews over time
3. **Post to GitHub** for transparency

### **For CI/CD Integration**

1. **Use Watch Mode** for continuous monitoring
2. **Enable email** for notifications
3. **Configure admin emails** for system alerts

### **For Large PRs**

1. **Use gpt-4.1** - 1M token context handles large diffs
2. **Disable gpt-4o-mini** if over rate limits
3. **Increase timeout** if needed

---

## 🚦 Performance

| Mode | PRs/Hour | Cost | Latency |
|------|----------|------|---------|
| PHI-4 only | Unlimited | $0 | ~30s |
| Cursor Agent only | ~40 | $0 | ~45s |
| CircuIT only | ~60 | Free tier | ~45s |
| Multi-model (4) | ~15 | Free tier | ~120s |

**Recommendation:** Use all 4 models for best quality, or PHI-4 + Cursor Agent + gpt-4.1 for balance.

---

## 📞 Support

- **CircuIT Issues:** WebEx Chat AI API space
- **GitHub Issues:** Check your Enterprise GitHub admin
- **PHI-4/Ollama:** https://ollama.ai/
- **System Logs:** Check `pr_review.log`

---

## 🎉 You're Ready!

```bash
./run_multi_model_review.sh
```

**Happy Reviewing! 🚀**

