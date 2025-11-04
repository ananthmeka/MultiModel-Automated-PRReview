# 📖 Multi-Model PR Review System - Configuration Guide

Complete guide to all configuration options in `review_config.yaml`.

---

## 🎯 Quick Start Examples

###  **Example 1: Review Latest 2 PRs**
```yaml
mode:
  type: "singlestep"
  singlestep:
    selection_method: "latest"
    latest:
      count: 2
```

### **Example 2: Review Specific PRs**
```yaml
mode:
  type: "singlestep"
  singlestep:
    selection_method: "specific"
    specific:
      pr_numbers: [5174, 5172, 5171]
```

### **Example 3: Review PRs from Last Hour**
```yaml
mode:
  type: "singlestep"
  singlestep:
    selection_method: "time"
    time:
      lookback_minutes: 60
```

---

## 📋 Complete Configuration Reference

### **1. PR Selection Methods**

#### **Option A: Time-Based Selection**
```yaml
mode:
  singlestep:
    selection_method: "time"
    time:
      lookback_minutes: 120  # Past 10, 20, 60, 120 minutes
```
**Use when**: You want to review PRs from a specific time window.

#### **Option B: Latest N PRs**
```yaml
mode:
  singlestep:
    selection_method: "latest"
    latest:
      count: 3  # Latest 1, 2, 3, 5, 10 PRs
```
**Use when**: You want to review the N most recent PRs regardless of time.

#### **Option C: Specific PR Numbers**
```yaml
mode:
  singlestep:
    selection_method: "specific"
    specific:
      pr_numbers: [5174, 5172, 5170]  # Exact PR numbers
```
**Use when**: You want to review specific PRs manually.

---

### **2. Review Frequency Control**

#### **Option A: On Create (One-Time Review)**
```yaml
review_frequency:
  trigger: "on_create"  # Review only when PR is first created
  tracking:
    enabled: true
    tracking_file: "./reviewed_prs.json"
```

**Behavior:**
- ✅ Reviews PR once when first created
- ❌ Skips PR if already reviewed
- 📝 Tracks reviewed PRs in `reviewed_prs.json`

**Use when**: You want to review each PR only once at creation time.

#### **Option B: On Update (Every Change)**
```yaml
review_frequency:
  trigger: "on_update"  # Review on every update
  tracking:
    enabled: false
```

**Behavior:**
- ✅ Reviews PR every time it's updated
- ✅ Reviews on new commits, force-pushes
- 📝 No tracking needed

**Use when**: You want fresh reviews after each code change.

#### **Option C: Manual (On-Demand)**
```yaml
review_frequency:
  trigger: "manual"  # Only when manually triggered
  tracking:
    enabled: false
```

**Behavior:**
- ✅ Reviews only when you explicitly run the system
- ✅ Ignores tracking
- ✅ Best for specific PR numbers

**Use when**: You want full control over when reviews happen.

---

### **3. Post-Processing Options**

#### **Save to File**
```yaml
post_processing:
  save:
    enabled: true
    directory: "./pr_reviews"
    filename_format: "PR_{pr_number}_{timestamp}.md"
```

**Options:**
- `enabled`: true/false
- `directory`: Where to save files
- `filename_format`: Template for filenames

#### **Display in Console**
```yaml
post_processing:
  display:
    enabled: true
    show_full_review: true
    show_summary_only: false
```

**Options:**
- `enabled`: true/false
- `show_full_review`: Show complete review
- `show_summary_only`: Show only summary stats

#### **Send Email**
```yaml
post_processing:
  communicate:
    enabled: true
    
    email:
      smtp_server: "smtp.cisco.com"
      smtp_port: 587
      from_address: "pr-review-bot@cisco.com"
      subject: "GenAI Code Review - PR #{pr_number}: {pr_title}"
    
    recipients:
      pr_owner:
        enabled: true  # Send to PR author
      
      pr_owner_manager:
        enabled: false  # Send to author's manager
      
      tool_admin:
        enabled: true
        emails: "admin1@cisco.com,admin2@cisco.com"
```

**Recipient Options:**
- ✅ **PR Owner**: Sends to PR author (fetched from GitHub)
- ✅ **Tool Admin**: Sends to configured admin emails
- ⚠️ **PR Owner Manager**: Requires additional setup

#### **Update Git (Post to GitHub)**
```yaml
post_processing:
  update_git:
    enabled: true
    comment_header: "## 🤖 GenAI Code Review"
    tag_reviewers: false
    frequency: "once"  # Options: "always", "once", "on_request"
```

**Frequency Options:**
- `always`: Post comment every time
- `once`: Post only once per PR (respects review_frequency.trigger)
- `on_request`: Only when manually requested

---

## 🎮 Common Use Cases

### **Use Case 1: Daily PR Review (Morning Routine)**

**Goal**: Review all PRs created overnight

```yaml
mode:
  type: "singlestep"
  singlestep:
    selection_method: "time"
    time:
      lookback_minutes: 720  # 12 hours

review_frequency:
  trigger: "on_create"  # Once per PR

post_processing:
  save:
    enabled: true
  display:
    enabled: true
  update_git:
    enabled: true
    frequency: "once"
```

### **Use Case 2: Review Specific PRs for Demo**

**Goal**: Review 3 specific PRs for demonstration

```yaml
mode:
  type: "singlestep"
  singlestep:
    selection_method: "specific"
    specific:
      pr_numbers: [5174, 5172, 5171]

review_frequency:
  trigger: "manual"  # Manual mode

post_processing:
  save:
    enabled: true
  display:
    enabled: true
  update_git:
    enabled: false  # Don't post to GitHub
```

### **Use Case 3: Continuous Monitoring (CI/CD)**

**Goal**: Review every PR update automatically

```yaml
mode:
  type: "watch"
  watch:
    poll_interval: 60  # Check every minute

review_frequency:
  trigger: "on_update"  # Review every change

post_processing:
  save:
    enabled: true
  communicate:
    enabled: true  # Email notifications
  update_git:
    enabled: true
    frequency: "always"  # Post every time
```

### **Use Case 4: Review Latest 5 PRs for Weekly Report**

**Goal**: Review 5 most recent PRs for weekly report

```yaml
mode:
  type: "singlestep"
  singlestep:
    selection_method: "latest"
    latest:
      count: 5

review_frequency:
  trigger: "manual"

post_processing:
  save:
    enabled: true
    directory: "./weekly_reviews"
  display:
    enabled: true
  update_git:
    enabled: false
```

---

## 🔧 Advanced Configuration

### **Combining Multiple Options**

You can enable multiple post-processing options:

```yaml
post_processing:
  save:
    enabled: true  # ✅ Save to file
  display:
    enabled: true  # ✅ Show in console
  communicate:
    enabled: true  # ✅ Send email
  update_git:
    enabled: true  # ✅ Post to GitHub
```

All four will execute in sequence!

---

## 📊 Configuration Examples by Scenario

### **POC/Demo Mode**
```yaml
selection_method: "specific"
pr_numbers: [5174]
trigger: "manual"
save: enabled
display: enabled
update_git: disabled
```

### **Production Mode**
```yaml
selection_method: "time"
lookback_minutes: 60
trigger: "on_create"
save: enabled
communicate: enabled
update_git: enabled
```

### **CI/CD Integration**
```yaml
mode: "watch"
trigger: "on_update"
save: enabled
communicate: enabled
update_git: enabled
```

---

## 🎯 Quick Configuration Templates

Copy-paste these into your `review_config.yaml`:

### **Template 1: Latest 2 PRs (POC)**
```yaml
mode:
  type: "singlestep"
  singlestep:
    selection_method: "latest"
    latest:
      count: 2

review_frequency:
  trigger: "on_create"

post_processing:
  save:
    enabled: true
  display:
    enabled: true
  update_git:
    enabled: true
```

### **Template 2: Specific PRs (Testing)**
```yaml
mode:
  type: "singlestep"
  singlestep:
    selection_method: "specific"
    specific:
      pr_numbers: [5174, 5172]

review_frequency:
  trigger: "manual"

post_processing:
  save:
    enabled: true
  display:
    enabled: true
  update_git:
    enabled: false
```

### **Template 3: Time Window (Production)**
```yaml
mode:
  type: "singlestep"
  singlestep:
    selection_method: "time"
    time:
      lookback_minutes: 120

review_frequency:
  trigger: "on_create"

post_processing:
  save:
    enabled: true
  display:
    enabled: true
  communicate:
    enabled: true
  update_git:
    enabled: true
```

---

## 💡 Pro Tips

1. **Start with "latest" method** - Easiest for POC
2. **Use "on_create" for production** - Avoids duplicate reviews
3. **Enable multiple post-processing** - Save + Display + GitHub
4. **Test with display only first** - Don't post to GitHub until confident
5. **Use "specific" for demos** - Full control

---

## 🆘 Troubleshooting

### **"All PRs already reviewed"**
- Set `trigger: "manual"` or `trigger: "on_update"`
- Or delete `reviewed_prs.json` to reset tracking

### **"No PRs found"**
- Increase `lookback_minutes`
- Use `selection_method: "latest"`
- Check `max_age_days` setting

### **Email not sending**
- Verify SMTP settings
- Check recipient emails
- Review firewall settings

---

**Need help? Check `MULTI_MODEL_README.md` for full documentation!**

