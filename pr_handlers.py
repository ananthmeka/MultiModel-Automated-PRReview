#!/usr/bin/env python3
"""
PR Handlers - GitHub fetcher and post-processing handlers
"""

import os
import json
import logging
import smtplib
import requests
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class GitHubPRFetcher:
    """Fetches PRs from GitHub/GitHub Enterprise"""
    
    def __init__(self, config: Dict):
        self.token = config['github']['token']
        self.repo_owner = config['github']['repo_owner']
        self.repo_name = config['github']['repo_name']
        enterprise_url = config['github'].get('enterprise_url', '')
        
        # PR selection configuration
        pr_selection = config['mode'].get('pr_selection', {})
        self.sort_by = pr_selection.get('sort_by', 'updated')  # 'created' or 'updated'
        self.max_age_days = pr_selection.get('max_age_days', 30)
        
        # Support GitHub Enterprise
        if enterprise_url and enterprise_url != '':
            enterprise_url = enterprise_url.rstrip('/')
            self.base_url = f"{enterprise_url}/api/v3"
        else:
            self.base_url = "https://api.github.com"
        
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        self.logger = logging.getLogger('GitHubPRFetcher')
    
    def get_recent_prs(self, minutes: int = 10) -> List[Dict]:
        """Get PRs updated/created in the last N minutes"""
        try:
            url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls"
            params = {
                "state": "open",
                "sort": self.sort_by,  # Use configured sort: 'created' or 'updated'
                "direction": "desc",
                "per_page": 20  # Increased to support "latest N" selection
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            all_prs = response.json()
            
            # Filter by time
            cutoff_time = datetime.utcnow() - timedelta(minutes=minutes)
            recent_prs = []
            
            for pr in all_prs:
                updated_at = datetime.strptime(pr['updated_at'], '%Y-%m-%dT%H:%M:%SZ')
                created_at = datetime.strptime(pr['created_at'], '%Y-%m-%dT%H:%M:%SZ')
                age_days = (datetime.utcnow() - created_at).days
                
                # Skip PRs older than max_age_days
                if age_days > self.max_age_days:
                    self.logger.debug(f"  Skipping PR #{pr['number']} (too old: {age_days} days)")
                    continue
                
                # Check if PR meets the time criteria
                time_field = created_at if self.sort_by == 'created' else updated_at
                
                if time_field > cutoff_time:
                    recent_prs.append(pr)
                    # Log why this PR was selected
                    time_since_update = int((datetime.utcnow() - updated_at).total_seconds()/60)
                    self.logger.info(f"  Selected PR #{pr['number']}: '{pr['title'][:50]}...' "
                                   f"(created {age_days} days ago, updated {time_since_update} min ago)")
            
            sort_type = "created" if self.sort_by == 'created' else "updated"
            self.logger.info(f"Found {len(recent_prs)} PRs {sort_type} in last {minutes} minutes")
            
            # If no recent PRs, return the latest one (respecting max_age_days)
            if not recent_prs and all_prs:
                # Filter by max age
                valid_prs = []
                for pr in all_prs:
                    created_at = datetime.strptime(pr['created_at'], '%Y-%m-%dT%H:%M:%SZ')
                    age_days = (datetime.utcnow() - created_at).days
                    if age_days <= self.max_age_days:
                        valid_prs.append(pr)
                
                if valid_prs:
                    latest_pr = valid_prs[0]
                    updated_at = datetime.strptime(latest_pr['updated_at'], '%Y-%m-%dT%H:%M:%SZ')
                    created_at = datetime.strptime(latest_pr['created_at'], '%Y-%m-%dT%H:%M:%SZ')
                    age_days = (datetime.utcnow() - created_at).days
                    time_since_update = int((datetime.utcnow() - updated_at).total_seconds() / 60)
                    
                    self.logger.info(f"No PRs in last {minutes} min. Returning latest {sort_type} PR:")
                    self.logger.info(f"  PR #{latest_pr['number']}: '{latest_pr['title'][:50]}...' "
                                   f"(created {age_days} days ago, last updated {time_since_update} min ago)")
                    print(f"\n  ℹ️  Note: No PRs {sort_type} in last {minutes} min.")
                    print(f"           Selected latest {sort_type} PR #{latest_pr['number']}")
                    print(f"           (created {age_days} days ago, updated {time_since_update} min ago)\n")
                    recent_prs = [latest_pr]
                else:
                    self.logger.warning(f"No PRs found within {self.max_age_days} day age limit")
                    print(f"\n  ⚠️  No PRs found within {self.max_age_days} day age limit\n")
            
            return recent_prs
            
        except Exception as e:
            self.logger.error(f"Error fetching PRs: {e}")
            return []
    
    def get_latest_n_prs(self, count: int) -> List[Dict]:
        """Get the latest N PRs"""
        try:
            url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls"
            params = {
                "state": "open",
                "sort": self.sort_by,
                "direction": "desc",
                "per_page": count
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            all_prs = response.json()
            
            # Filter by max age
            valid_prs = []
            for pr in all_prs[:count]:
                created_at = datetime.strptime(pr['created_at'], '%Y-%m-%dT%H:%M:%SZ')
                age_days = (datetime.utcnow() - created_at).days
                
                if age_days <= self.max_age_days:
                    valid_prs.append(pr)
                    self.logger.info(f"  Selected PR #{pr['number']}: '{pr['title'][:50]}...' "
                                   f"(created {age_days} days ago)")
            
            self.logger.info(f"Found {len(valid_prs)} latest PRs (requested: {count})")
            return valid_prs
            
        except Exception as e:
            self.logger.error(f"Error fetching latest PRs: {e}")
            return []
    
    def get_specific_prs(self, pr_numbers: List[int]) -> List[Dict]:
        """Get specific PRs by PR numbers"""
        prs = []
        
        for pr_number in pr_numbers:
            try:
                url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls/{pr_number}"
                response = requests.get(url, headers=self.headers)
                response.raise_for_status()
                
                pr = response.json()
                
                # Check if PR is open
                if pr['state'] == 'open':
                    created_at = datetime.strptime(pr['created_at'], '%Y-%m-%dT%H:%M:%SZ')
                    age_days = (datetime.utcnow() - created_at).days
                    
                    prs.append(pr)
                    self.logger.info(f"  Loaded PR #{pr_number}: '{pr['title'][:50]}...' "
                                   f"(created {age_days} days ago, state: {pr['state']})")
                else:
                    self.logger.warning(f"  PR #{pr_number} is {pr['state']}, skipping")
                    
            except Exception as e:
                self.logger.error(f"Error fetching PR #{pr_number}: {e}")
        
        self.logger.info(f"Loaded {len(prs)}/{len(pr_numbers)} specified PRs")
        return prs
    
    def get_pr_diff(self, pr_number: int) -> str:
        """Get the diff for a specific PR"""
        try:
            url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/pulls/{pr_number}"
            headers = {**self.headers, "Accept": "application/vnd.github.v3.diff"}
            
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            return response.text
            
        except Exception as e:
            self.logger.error(f"Error fetching diff for PR #{pr_number}: {e}")
            return "Diff unavailable"
    
    def get_pr_details(self, pr_number: int) -> Optional[Dict]:
        """Get detailed information about a PR"""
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
                'author_email': self._get_user_email(pr['user']['login']),
                'url': pr['html_url'],
                'state': pr['state'],
                'created_at': pr['created_at'],
                'updated_at': pr['updated_at'],
                'files_changed': pr['changed_files'],
                'additions': pr['additions'],
                'deletions': pr['deletions'],
                'diff': diff
            }
            
        except Exception as e:
            self.logger.error(f"Error fetching PR details: {e}")
            return None
    
    def _get_user_email(self, username: str) -> Optional[str]:
        """Get user email (best effort)"""
        try:
            url = f"{self.base_url}/users/{username}"
            response = requests.get(url, headers=self.headers)
            if response.status_code == 200:
                user_data = response.json()
                return user_data.get('email')
            return None
        except:
            return None
    
    def post_comment(self, pr_number: int, comment_text: str) -> bool:
        """Post a comment to the PR"""
        try:
            url = f"{self.base_url}/repos/{self.repo_owner}/{self.repo_name}/issues/{pr_number}/comments"
            
            payload = {"body": comment_text}
            
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            
            self.logger.info(f"Posted comment to PR #{pr_number}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error posting comment: {e}")
            return False


class PostProcessor:
    """Handles post-processing of reviews (save, display, email, GitHub)"""
    
    def __init__(self, config: Dict, github_fetcher: GitHubPRFetcher):
        self.config = config['post_processing']
        self.github = github_fetcher
        self.logger = logging.getLogger('PostProcessor')
    
    def process(self, pr_data: Dict, review_summary: Dict):
        """Process review according to configured options"""
        results = {
            'saved': False,
            'displayed': False,
            'emailed': False,
            'posted': False
        }
        
        # 1. Save to file
        if self.config.get('save', {}).get('enabled', False):
            results['saved'] = self._save_to_file(pr_data, review_summary)
        
        # 2. Display in UI
        if self.config.get('display', {}).get('enabled', True):
            results['displayed'] = self._display_ui(pr_data, review_summary)
        
        # 3. Send email
        if self.config.get('communicate', {}).get('enabled', False):
            results['emailed'] = self._send_email(pr_data, review_summary)
        
        # 4. Post to GitHub
        if self.config.get('update_git', {}).get('enabled', False):
            results['posted'] = self._post_to_github(pr_data, review_summary)
        
        return results
    
    def _save_to_file(self, pr_data: Dict, review_summary: Dict) -> bool:
        """Save review to file"""
        try:
            config = self.config['save']
            directory = Path(config['directory'])
            directory.mkdir(parents=True, exist_ok=True)
            
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = config['filename_format'].format(
                pr_number=pr_data['number'],
                timestamp=timestamp
            )
            
            filepath = directory / filename
            
            # Build file content
            content = self._format_review_for_file(pr_data, review_summary)
            
            # Write file
            with open(filepath, 'w') as f:
                f.write(content)
            
            self.logger.info(f"Saved review to {filepath}")
            print(f"💾 Review saved to: {filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving to file: {e}")
            return False
    
    def _display_ui(self, pr_data: Dict, review_summary: Dict) -> bool:
        """Display review in terminal UI"""
        try:
            print("\n" + "="*80)
            print(f"📋 CODE REVIEW RESULTS - PR #{pr_data['number']}")
            print("="*80)
            print(f"Title: {pr_data['title']}")
            print(f"Author: {pr_data['author']}")
            print(f"URL: {pr_data['url']}")
            print(f"Models Used: {', '.join(review_summary['models_used'])}")
            print(f"Summarized by: {review_summary['summarizer_model']}")
            print("="*80)
            print()
            print(review_summary['summary'])
            print()
            print("="*80)
            return True
            
        except Exception as e:
            self.logger.error(f"Error displaying UI: {e}")
            return False
    
    def _send_email(self, pr_data: Dict, review_summary: Dict) -> bool:
        """Send review via email"""
        try:
            comm_config = self.config['communicate']
            email_config = comm_config['email']
            recipients_config = comm_config['recipients']
            
            # Build recipient list
            recipients = []
            
            # PR Owner
            if recipients_config['pr_owner']['enabled'] and pr_data.get('author_email'):
                recipients.append(pr_data['author_email'])
            
            # Tool Admin
            if recipients_config['tool_admin']['enabled']:
                admin_emails = [e.strip() for e in recipients_config['tool_admin']['emails'].split(',')]
                recipients.extend(admin_emails)
            
            if not recipients:
                self.logger.warning("No email recipients configured")
                return False
            
            # Build email
            subject = email_config['subject'].format(
                pr_number=pr_data['number'],
                pr_title=pr_data['title']
            )
            
            body = self._format_review_for_email(pr_data, review_summary)
            
            # Send email
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = email_config['from_address']
            msg['To'] = ', '.join(recipients)
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Connect and send
            with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
                server.starttls()
                # Note: Add authentication if required
                server.send_message(msg)
            
            self.logger.info(f"Email sent to {len(recipients)} recipients")
            print(f"📧 Email sent to: {', '.join(recipients)}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error sending email: {e}")
            print(f"⚠️  Email sending failed: {e}")
            return False
    
    def _post_to_github(self, pr_data: Dict, review_summary: Dict) -> bool:
        """Post review as GitHub comment"""
        try:
            comment = self._format_review_for_github(pr_data, review_summary)
            success = self.github.post_comment(pr_data['number'], comment)
            
            if success:
                print(f"✅ Posted review to PR #{pr_data['number']}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error posting to GitHub: {e}")
            return False
    
    def _format_review_for_file(self, pr_data: Dict, review_summary: Dict) -> str:
        """Format review for file output"""
        return f"""# Code Review - PR #{pr_data['number']}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## PR Information
- **Title:** {pr_data['title']}
- **Author:** {pr_data['author']}
- **URL:** {pr_data['url']}
- **Files Changed:** {pr_data['files_changed']}
- **Additions:** {pr_data['additions']} / **Deletions:** {pr_data['deletions']}

## Review Details
- **Models Used:** {', '.join(review_summary['models_used'])}
- **Summarized by:** {review_summary['summarizer_model']}

---

{review_summary['summary']}

---

*Generated by Multi-Model PR Review System*
"""
    
    def _format_review_for_email(self, pr_data: Dict, review_summary: Dict) -> str:
        """Format review for email"""
        return f"""Code Review for PR #{pr_data['number']}: {pr_data['title']}

PR Author: {pr_data['author']}
PR URL: {pr_data['url']}

Models Used: {', '.join(review_summary['models_used'])}
Summarized by: {review_summary['summarizer_model']}

{'-' * 70}

{review_summary['summary']}

{'-' * 70}

This is an automated code review generated by the Multi-Model PR Review System.
"""
    
    def _format_review_for_github(self, pr_data: Dict, review_summary: Dict) -> str:
        """Format review for GitHub comment"""
        header = self.config['update_git']['comment_header']
        
        return f"""{header}

**Models Used:** {', '.join(review_summary['models_used'])}  
**Summarized by:** {review_summary['summarizer_model']}  
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

{review_summary['summary']}

---

*🤖 This review was automatically generated by the Multi-Model PR Review System*
"""

