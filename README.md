# 🤖 PR Review System with Local Phi-4 Model

Automated Pull Request review system using the Phi-4 language model running locally via Ollama.

## 📋 Features

- ✅ Fetches recent PRs from GitHub (last 10 minutes or latest)
- ✅ Reviews code using local Phi-4 model
- ✅ Analyzes code quality, security, and best practices
- ✅ Optionally posts reviews back to GitHub
- ✅ No external API costs - runs completely locally

## 🚀 Quick Start

### Prerequisites

1. **macOS** (you're already on it)
2. **Python 3** (already installed)
3. **Ollama** - Download from: https://ollama.ai/download/mac
4. **GitHub Personal Access Token** - Create at: https://github.com/settings/tokens

### Installation Steps

```bash
# 1. Navigate to this directory
cd /Users/anmeka/PR-REVIEW-Local-Model

# 2. Make the run script executable
chmod +x run_phi4_pr_review.sh

# 3. Create your configuration
cp config.example.sh config.sh

# 4. Edit config.sh with your GitHub credentials
nano config.sh  # or use your preferred editor
```

### Configuration

Edit `config.sh` and add your credentials:

**For Public GitHub (github.com):**
```bash
export GITHUB_TOKEN='ghp_your_token_here'
export GITHUB_REPO_OWNER='your_username'
export GITHUB_REPO_NAME='your_repo'
```

**For Cisco GitHub Enterprise (aci-github.cisco.com):**
```bash
export GITHUB_TOKEN='your_cisco_github_token'
export GITHUB_REPO_OWNER='ndi'
export GITHUB_REPO_NAME='aci-telemetry'
export GITHUB_ENTERPRISE_URL='https://aci-github.cisco.com'
```

### Running the PR Review System

```bash
./run_phi4_pr_review.sh
```

Or manually:

```bash
# Load config
source config.sh

# Run the reviewer
python3 phi4_pr_reviewer.py
```

## 📝 How It Works

1. **Fetches PRs**: Gets open PRs from GitHub that were updated in the last 10 minutes
2. **Falls back**: If no recent PRs, reviews the latest open PR
3. **Analyzes**: Sends PR diff to local Phi-4 model for review
4. **Reviews**: Phi-4 analyzes code quality, security, bugs, and best practices
5. **Reports**: Displays comprehensive review in terminal
6. **Optional**: Can post review comments back to GitHub

## 🎯 What Gets Reviewed

The system checks for:

- **Critical Issues**: Bugs, security vulnerabilities, breaking changes
- **Code Quality**: Readability, maintainability, best practices
- **Suggestions**: Specific improvements with examples
- **Approval Status**: Approve / Request Changes / Comment

## 🔧 Customization

### Change Review Time Window

Edit `phi4_pr_reviewer.py`, line 408:

```python
orchestrator.run_review_cycle(minutes=10, post_to_github=False)
#                              ^^^^^^^^^^  Change to 30, 60, etc.
```

### Enable Auto-Posting to GitHub

Change `post_to_github=True`:

```python
orchestrator.run_review_cycle(minutes=10, post_to_github=True)
```

### Use Different Model

Edit line 26 in `phi4_pr_reviewer.py`:

```python
self.model = "phi4"  # Change to "mistral", "llama3", etc.
```

## 📂 Files

- `phi4_pr_reviewer.py` - Main PR review system
- `run_phi4_pr_review.sh` - Quick start script
- `config.example.sh` - Configuration template
- `config.sh` - Your configuration (create from example)

## 🐛 Troubleshooting

### Error: "Ollama is not running"

```bash
ollama serve
```

### Error: "Phi-4 model not found"

```bash
ollama pull phi4
```

### Error: "GitHub API rate limit"

Your token may have insufficient permissions. Create a new token with:
- `repo` scope (for private repos)
- `public_repo` scope (for public repos)

### Error: "requests module not found"

```bash
pip3 install requests
```

## 💡 Tips

- **First run**: Phi-4 download takes ~5-10 minutes (~8GB)
- **Review time**: Each PR review takes 30-60 seconds
- **Token expiry**: GitHub tokens don't expire unless you set an expiration
- **Multiple repos**: Create multiple config files (config-repo1.sh, config-repo2.sh)

## 🎓 Next Steps

1. **Schedule automatic reviews**: Use cron to run every 10 minutes
2. **Integrate with CI/CD**: Add to GitHub Actions workflow
3. **Try other models**: Experiment with mistral, llama3, codellama
4. **Custom prompts**: Modify `_build_review_prompt()` for specific needs

## 📚 Resources

- Ollama: https://ollama.ai
- Phi-4 Model: https://ollama.ai/library/phi4
- GitHub API: https://docs.github.com/en/rest
- Create GitHub Token: https://github.com/settings/tokens

## 📄 License

Free to use and modify for your needs.

---

**Happy Reviewing! 🎉**

