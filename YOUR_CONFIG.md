# ✅ Your Corrected Configuration

Based on your repo details, here's what your `config.sh` should look like:

## **Correct Configuration for ndi/aci-telemetry**

Create `config.sh` with these values:

```bash
# Configuration for Phi-4 PR Review System

# Your GitHub token (get from https://aci-github.cisco.com/settings/tokens)
export GITHUB_TOKEN='your_actual_token_here'

# Repository owner (just the organization name)
export GITHUB_REPO_OWNER='ndi'

# Repository name (just the repo name, not the full path)
export GITHUB_REPO_NAME='aci-telemetry'

# Cisco GitHub Enterprise URL
export GITHUB_ENTERPRISE_URL='https://aci-github.cisco.com'
```

---

## **What Was Wrong:**

### ❌ Your Original (Incorrect):
```bash
export GITHUB_REPO_OWNER='ndi/aci-telemetry/'
export GITHUB_REPO_NAME='https://aci-github.cisco.com/'
```

### ✅ Corrected Version:
```bash
export GITHUB_REPO_OWNER='ndi'
export GITHUB_REPO_NAME='aci-telemetry'
export GITHUB_ENTERPRISE_URL='https://aci-github.cisco.com'
```

---

## **Key Points:**

1. **GITHUB_REPO_OWNER** = Just the org/username (`ndi`)
   - ❌ Not: `ndi/aci-telemetry/`
   - ✅ Yes: `ndi`

2. **GITHUB_REPO_NAME** = Just the repo name (`aci-telemetry`)
   - ❌ Not: `https://aci-github.cisco.com/`
   - ✅ Yes: `aci-telemetry`

3. **GITHUB_ENTERPRISE_URL** = Base URL of your GitHub Enterprise
   - ✅ Yes: `https://aci-github.cisco.com`

---

## **Quick Setup:**

```bash
# Navigate to directory
cd /Users/anmeka/PR-REVIEW-Local-Model

# Copy the example config
cp config.example.sh config.sh

# Edit with your values
nano config.sh

# Paste this (replace 'your_actual_token_here' with your real token):
export GITHUB_TOKEN='your_actual_token_here'
export GITHUB_REPO_OWNER='ndi'
export GITHUB_REPO_NAME='aci-telemetry'
export GITHUB_ENTERPRISE_URL='https://aci-github.cisco.com'

# Save and exit (Ctrl+X, then Y, then Enter)

# Run the system
./run_phi4_pr_review.sh
```

---

## **Getting Your Token:**

1. Go to: https://aci-github.cisco.com/settings/tokens
2. Click "Generate new token"
3. Give it a name like "PR Review Bot"
4. Select scopes:
   - ✅ `repo` (full control of private repos)
   - ✅ `read:org` (read org data)
5. Click "Generate token"
6. **Copy the token immediately** (you won't see it again!)
7. Paste it in your `config.sh`

---

**Ready to go! 🚀**

