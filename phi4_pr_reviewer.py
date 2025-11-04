#!/usr/bin/env python3
"""
Automated PR Review System using Local Phi-4 Model via Ollama
Fetches recent PRs from GitHub and reviews them using Phi-4
"""

import os
import sys
import json
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional


class OllamaPhi4Reviewer:
    """Code reviewer using local Phi-4 model via Ollama"""
    
    def __init__(self, ollama_url="http://localhost:11434"):
        """
        Initialize the Phi-4 reviewer
        
        Args:
            ollama_url: URL where Ollama is running (default: localhost:11434)
        """
        self.ollama_url = ollama_url
        self.model = "phi4"
        
    def check_ollama_status(self) -> bool:
        """Check if Ollama is running and Phi-4 is available"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m.get('name', '') for m in models]
                
                if any('phi4' in name.lower() for name in model_names):
                    print("✅ Ollama is running and Phi-4 is available")
                    return True
                else:
                    print("⚠️  Ollama is running but Phi-4 is not installed")
                    print("   Run: ollama pull phi4")
                    return False
            return False
        except requests.exceptions.RequestException:
            print("❌ Ollama is not running")
            print("   Start it with: ollama serve")
            return False
    
    def review_code(self, pr_data: Dict) -> Optional[Dict]:
        """
        Review a PR using Phi-4
        
        Args:
            pr_data: Dictionary containing PR information
            
        Returns:
            Dict with review results
        """
        prompt = self._build_review_prompt(pr_data)
        
        try:
            print(f"🤖 Reviewing PR #{pr_data['number']}: {pr_data['title']}")
            print(f"   Using model: {self.model}")
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "num_predict": 2000
                }
            }
            
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=180
            )
            response.raise_for_status()
            
            result = response.json()
            review_text = result.get('response', '')
            
            return {
                'success': True,
                'pr_number': pr_data['number'],
                'pr_title': pr_data['title'],
                'review': review_text,
                'model': self.model,
                'timestamp': datetime.now().isoformat()
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'success': False,
                'pr_number': pr_data['number'],
                'error': str(e)
            }
    
    def _build_review_prompt(self, pr_data: Dict) -> str:
        """Build a comprehensive review prompt"""
        
        prompt = f"""You are an expert code reviewer. Review this Pull Request thoroughly.

PR Information:
- Title: {pr_data['title']}
- Author: {pr_data['author']}
- Description: {pr_data.get('description', 'No description provided')}
- Files Changed: {pr_data.get('files_changed', 0)}

Code Changes:
{pr_data.get('diff', 'No diff available')}

Please provide a comprehensive code review covering:

1. SUMMARY: Brief overview of changes
2. CRITICAL ISSUES: Bugs, security issues, breaking changes (or "None found")
3. CODE QUALITY: Readability, maintainability, best practices
4. SUGGESTIONS: Specific improvements with examples
5. APPROVAL: Approve / Request Changes / Comment

Keep your review concise but thorough. Focus on actionable feedback.
"""
        return prompt


class GitHubPRFetcher:
    """Fetches PRs from GitHub"""
    
    def __init__(self, token: str, repo_owner: str, repo_name: str, enterprise_url: Optional[str] = None):
        """
        Initialize GitHub PR fetcher
        
        Args:
            token: GitHub personal access token
            repo_owner: Repository owner/organization
            repo_name: Repository name
            enterprise_url: GitHub Enterprise URL (e.g., 'https://aci-github.cisco.com')
        """
        self.token = token
        self.repo_owner = repo_owner
        self.repo_name = repo_name
        
        # Support for GitHub Enterprise
        if enterprise_url:
            # Remove trailing slash if present
            enterprise_url = enterprise_url.rstrip('/')
            self.base_url = f"{enterprise_url}/api/v3"
        else:
            self.base_url = "https://api.github.com"
        
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    def get_recent_prs(self, minutes: int = 10) -> List[Dict]:
        """
        Get PRs opened or updated in the last N minutes
        
        Args:
            minutes: Look back this many minutes (default: 10)
            
        Returns:
            List of PR dictionaries
        """
        print(f"🔍 Fetching PRs from {self.repo_owner}/{self.repo_name}")
        print(f"   Looking for PRs updated in last {minutes} minutes...")
        
        try:
            # Get open PRs sorted by updated date
            url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls"
            params = {
                "state": "open",
                "sort": "updated",
                "direction": "desc",
                "per_page": 10
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            all_prs = response.json()
            
            # Filter by time
            cutoff_time = datetime.utcnow() - timedelta(minutes=minutes)
            recent_prs = []
            
            for pr in all_prs:
                updated_at = datetime.strptime(pr['updated_at'], '%Y-%m-%dT%H:%M:%SZ')
                if updated_at > cutoff_time:
                    recent_prs.append(pr)
            
            print(f"✅ Found {len(recent_prs)} PRs updated in last {minutes} minutes")
            
            # If no recent PRs, return the latest one
            if not recent_prs and all_prs:
                print(f"   No PRs in last {minutes} min, returning latest PR")
                recent_prs = [all_prs[0]]
            
            return recent_prs
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching PRs: {e}")
            return []
    
    def get_pr_diff(self, pr_number: int) -> str:
        """
        Get the diff for a specific PR
        
        Args:
            pr_number: PR number
            
        Returns:
            Diff text
        """
        try:
            url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls/{pr_number}"
            headers = {**self.headers, "Accept": "application/vnd.github.v3.diff"}
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            return response.text
            
        except requests.exceptions.RequestException as e:
            print(f"⚠️  Error fetching diff for PR #{pr_number}: {e}")
            return "Diff unavailable"
    
    def get_pr_details(self, pr_number: int) -> Dict:
        """
        Get detailed information about a PR
        
        Args:
            pr_number: PR number
            
        Returns:
            PR details dictionary
        """
        try:
            url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls/{pr_number}"
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            pr = response.json()
            diff = self.get_pr_diff(pr_number)
            
            return {
                'number': pr['number'],
                'title': pr['title'],
                'description': pr.get('body', ''),
                'author': pr['user']['login'],
                'url': pr['html_url'],
                'state': pr['state'],
                'created_at': pr['created_at'],
                'updated_at': pr['updated_at'],
                'files_changed': pr['changed_files'],
                'additions': pr['additions'],
                'deletions': pr['deletions'],
                'diff': diff
            }
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error fetching PR details: {e}")
            return None
    
    def post_review_comment(self, pr_number: int, review_text: str) -> bool:
        """
        Post a review comment to the PR
        
        Args:
            pr_number: PR number
            review_text: Review content
            
        Returns:
            True if successful
        """
        try:
            url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/issues/{pr_number}/comments"
            
            payload = {
                "body": f"## 🤖 Automated Code Review (Phi-4)\n\n{review_text}"
            }
            
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            
            print(f"✅ Posted review comment to PR #{pr_number}")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error posting comment: {e}")
            return False


class PRReviewOrchestrator:
    """Orchestrates the complete PR review workflow"""
    
    def __init__(self, github_token: str, repo_owner: str, repo_name: str, enterprise_url: Optional[str] = None):
        """
        Initialize the orchestrator
        
        Args:
            github_token: GitHub token
            repo_owner: Repository owner
            repo_name: Repository name
            enterprise_url: GitHub Enterprise URL (optional)
        """
        self.fetcher = GitHubPRFetcher(github_token, repo_owner, repo_name, enterprise_url)
        self.reviewer = OllamaPhi4Reviewer()
    
    def run_review_cycle(self, minutes: int = 10, post_to_github: bool = False):
        """
        Complete review cycle: fetch PRs, review them, optionally post results
        
        Args:
            minutes: Look back this many minutes for PRs
            post_to_github: Whether to post reviews back to GitHub
        """
        print("=" * 80)
        print("🚀 PR REVIEW SYSTEM - PHI-4")
        print("=" * 80)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Check Ollama status
        if not self.reviewer.check_ollama_status():
            print("\n❌ Ollama/Phi-4 not ready. Exiting.")
            return
        
        print()
        
        # Fetch recent PRs
        prs = self.fetcher.get_recent_prs(minutes=minutes)
        
        if not prs:
            print("\n📭 No PRs found to review")
            return
        
        print(f"\n📝 Reviewing {len(prs)} PR(s)...\n")
        
        # Review each PR
        for pr in prs:
            print("-" * 80)
            pr_details = self.fetcher.get_pr_details(pr['number'])
            
            if not pr_details:
                continue
            
            # Perform review
            review_result = self.reviewer.review_code(pr_details)
            
            if review_result['success']:
                self.print_review(review_result)
                
                # Optionally post to GitHub
                if post_to_github:
                    print(f"\n📤 Posting review to GitHub...")
                    self.fetcher.post_review_comment(
                        pr_details['number'],
                        review_result['review']
                    )
            else:
                print(f"❌ Review failed: {review_result.get('error')}")
            
            print()
        
        print("=" * 80)
        print("✅ Review cycle completed!")
        print("=" * 80)
    
    def print_review(self, review_result: Dict):
        """Pretty print the review"""
        print(f"\n{'=' * 80}")
        print(f"📋 REVIEW FOR PR #{review_result['pr_number']}: {review_result['pr_title']}")
        print(f"{'=' * 80}")
        print(f"Model: {review_result['model']}")
        print(f"Timestamp: {review_result['timestamp']}")
        print(f"{'=' * 80}\n")
        print(review_result['review'])
        print(f"\n{'=' * 80}")


def main():
    """Main function"""
    
    print("🔍 Automated PR Review System with Phi-4\n")
    
    # Load configuration from environment
    github_token = os.environ.get('GITHUB_TOKEN')
    repo_owner = os.environ.get('GITHUB_REPO_OWNER')
    repo_name = os.environ.get('GITHUB_REPO_NAME')
    enterprise_url = os.environ.get('GITHUB_ENTERPRISE_URL')  # Optional: for GitHub Enterprise
    
    # If not in environment, prompt user
    if not all([github_token, repo_owner, repo_name]):
        print("Configuration needed. Please provide:\n")
        
        if not github_token:
            github_token = input("GitHub Personal Access Token: ").strip()
        if not repo_owner:
            repo_owner = input("Repository Owner (e.g., 'octocat'): ").strip()
        if not repo_name:
            repo_name = input("Repository Name (e.g., 'hello-world'): ").strip()
        if not enterprise_url:
            enterprise_input = input("GitHub Enterprise URL (leave empty for github.com): ").strip()
            if enterprise_input:
                enterprise_url = enterprise_input
    
    if not all([github_token, repo_owner, repo_name]):
        print("❌ Missing required configuration")
        print("\nSet environment variables:")
        print("  export GITHUB_TOKEN='your-github-token'")
        print("  export GITHUB_REPO_OWNER='owner'")
        print("  export GITHUB_REPO_NAME='repo'")
        print("  export GITHUB_ENTERPRISE_URL='https://github.enterprise.com'  # Optional")
        sys.exit(1)
    
    # Display configuration
    print("Configuration:")
    print(f"  Repository: {repo_owner}/{repo_name}")
    if enterprise_url:
        print(f"  GitHub Enterprise: {enterprise_url}")
    else:
        print(f"  GitHub: github.com (public)")
    print()
    
    # Create orchestrator
    orchestrator = PRReviewOrchestrator(github_token, repo_owner, repo_name, enterprise_url)
    
    # Run review cycle
    # Change post_to_github=True to automatically post reviews to GitHub
    orchestrator.run_review_cycle(minutes=10, post_to_github=False)


if __name__ == "__main__":
    main()

