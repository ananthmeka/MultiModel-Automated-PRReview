#!/usr/bin/env python3
"""
Multi-Model PR Review System
Reviews PRs using multiple AI models (PHI-4 + CircuIT + Cursor Agent) and provides unified feedback
"""

import os
import sys
import json
import yaml
import time
import base64
import logging
import smtplib
import requests
import subprocess
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class ConfigManager:
    """Manages configuration loading and environment variable substitution"""
    
    def __init__(self, config_file="review_config.yaml"):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(self.config_file, 'r') as f:
                config = yaml.safe_load(f)
            
            # Substitute environment variables
            config = self._substitute_env_vars(config)
            return config
            
        except FileNotFoundError:
            print(f"❌ Config file not found: {self.config_file}")
            sys.exit(1)
        except yaml.YAMLError as e:
            print(f"❌ Error parsing config: {e}")
            sys.exit(1)
    
    def _substitute_env_vars(self, obj):
        """Recursively substitute ${VAR} with environment variables"""
        if isinstance(obj, dict):
            return {k: self._substitute_env_vars(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._substitute_env_vars(item) for item in obj]
        elif isinstance(obj, str) and obj.startswith('${') and obj.endswith('}'):
            var_name = obj[2:-1]
            return os.environ.get(var_name, obj)
        return obj


class CircuITReviewer:
    """Handles reviews using Cisco CircuIT API"""
    
    def __init__(self, config: Dict):
        self.client_id = config['circuit']['client_id']
        self.client_secret = config['circuit']['client_secret']
        self.app_key = config['circuit']['app_key']
        self.models = [m for m in config['circuit']['models'] if m['enabled']]
        
        self.token_url = "https://id.cisco.com/oauth2/default/v1/token"
        self.api_base = "https://chat-ai.cisco.com/openai/deployments"
        self.access_token = None
        self.token_expiry = None
        
        self.logger = logging.getLogger('CircuITReviewer')
    
    def get_access_token(self) -> Optional[str]:
        """Get or refresh OAuth2 access token"""
        # Check if token is still valid
        if self.access_token and self.token_expiry:
            if datetime.now() < self.token_expiry:
                return self.access_token
        
        try:
            credentials = f"{self.client_id}:{self.client_secret}"
            encoded = base64.b64encode(credentials.encode('utf-8')).decode('utf-8')
            
            headers = {
                "Accept": "*/*",
                "Content-Type": "application/x-www-form-urlencoded",
                "Authorization": f"Basic {encoded}"
            }
            
            response = requests.post(self.token_url, headers=headers, 
                                    data="grant_type=client_credentials", timeout=10)
            response.raise_for_status()
            
            token_data = response.json()
            self.access_token = token_data.get('access_token')
            expires_in = token_data.get('expires_in', 3600)
            self.token_expiry = datetime.now() + timedelta(seconds=expires_in - 60)
            
            self.logger.info("CircuIT access token obtained")
            return self.access_token
            
        except Exception as e:
            self.logger.error(f"Failed to get access token: {e}")
            return None
    
    def review_pr(self, pr_data: Dict, model_name: str) -> Optional[Dict]:
        """Review a PR using specified CircuIT model"""
        if not self.get_access_token():
            return None
        
        try:
            endpoint = f"{self.api_base}/{model_name}/chat/completions"
            
            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "api-key": self.access_token
            }
            
            prompt = self._build_review_prompt(pr_data)
            
            payload = {
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert code reviewer. Provide thorough, constructive feedback."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "user": json.dumps({"appkey": self.app_key}),
                "stop": ["<|im_end|>"],
                "temperature": 0.3
            }
            
            self.logger.info(f"Reviewing with {model_name}...")
            response = requests.post(endpoint, headers=headers, json=payload, timeout=180)
            response.raise_for_status()
            
            result = response.json()
            
            if 'choices' in result and len(result['choices']) > 0:
                review_text = result['choices'][0]['message']['content']
                
                return {
                    'success': True,
                    'model': model_name,
                    'review': review_text,
                    'usage': result.get('usage', {}),
                    'timestamp': datetime.now().isoformat()
                }
            
            return {'success': False, 'model': model_name, 'error': 'Invalid response'}
            
        except Exception as e:
            self.logger.error(f"CircuIT review failed ({model_name}): {e}")
            return {'success': False, 'model': model_name, 'error': str(e)}
    
    def _build_review_prompt(self, pr_data: Dict) -> str:
        """Build review prompt"""
        return f"""Review this Pull Request thoroughly.

PR Information:
- Title: {pr_data['title']}
- Author: {pr_data['author']}
- Description: {pr_data.get('description', 'No description')}
- Files Changed: {pr_data.get('files_changed', 0)}

Code Changes:
{pr_data.get('diff', 'No diff available')}

Provide a comprehensive review covering:
1. **Critical Issues**: Bugs, security, breaking changes
2. **Code Quality**: Readability, maintainability
3. **Performance**: Potential improvements
4. **Best Practices**: Language-specific recommendations
5. **Suggestions**: Specific improvements with examples
6. **Approval**: Approve / Request Changes / Comment

Be concise but thorough."""


class LocalPhi4Reviewer:
    """Handles reviews using local PHI-4 via Ollama"""
    
    def __init__(self, config: Dict):
        self.ollama_url = config['local']['ollama_url']
        self.model = config['local']['model']
        self.enabled = config['local']['enabled']
        self.logger = logging.getLogger('LocalPhi4Reviewer')
    
    def check_available(self) -> bool:
        """Check if Ollama and PHI-4 are available"""
        if not self.enabled:
            return False
        
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                return any('phi4' in m.get('name', '').lower() for m in models)
            return False
        except:
            return False
    
    def review_pr(self, pr_data: Dict) -> Optional[Dict]:
        """Review a PR using PHI-4"""
        try:
            prompt = self._build_review_prompt(pr_data)
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "num_predict": 2000
                }
            }
            
            self.logger.info(f"Reviewing with {self.model}...")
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
                'model': self.model,
                'review': review_text,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"PHI-4 review failed: {e}")
            return {'success': False, 'model': self.model, 'error': str(e)}
    
    def _build_review_prompt(self, pr_data: Dict) -> str:
        """Build review prompt"""
        return f"""Review this Pull Request.

PR: {pr_data['title']}
Author: {pr_data['author']}
Files Changed: {pr_data.get('files_changed', 0)}

Code Changes:
{pr_data.get('diff', 'No diff available')}

Provide a comprehensive review covering:
1. Critical Issues
2. Code Quality
3. Performance
4. Best Practices
5. Suggestions
6. Approval Status

Be concise and actionable."""


class CursorAgentReviewer:
    """Handles reviews using Cursor AI Agent via cursor-agent CLI"""
    
    def __init__(self, config: Dict):
        self.enabled = config['cursor_agent']['enabled']
        self.timeout = config['cursor_agent'].get('timeout', 180)
        self.logger = logging.getLogger('CursorAgentReviewer')
    
    def check_available(self) -> bool:
        """Check if cursor-agent CLI is available"""
        if not self.enabled:
            return False
        
        try:
            result = subprocess.run(
                ['cursor-agent', '--help'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                self.logger.info("cursor-agent CLI is available")
                return True
            return False
        except FileNotFoundError:
            self.logger.warning("cursor-agent CLI not found in PATH")
            return False
        except Exception as e:
            self.logger.warning(f"Failed to check cursor-agent availability: {e}")
            return False
    
    def review_pr(self, pr_data: Dict) -> Optional[Dict]:
        """Review a PR using Cursor AI Agent"""
        try:
            prompt = self._build_review_prompt(pr_data)
            
            self.logger.info("Reviewing with Cursor AI Agent...")
            
            # Call cursor-agent command
            result = subprocess.run(
                ['cursor-agent', '-p', prompt],
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            if result.returncode != 0:
                error_msg = result.stderr or "Unknown error"
                self.logger.error(f"cursor-agent failed: {error_msg}")
                return {
                    'success': False,
                    'model': 'cursor-agent',
                    'error': error_msg
                }
            
            review_text = result.stdout.strip()
            
            return {
                'success': True,
                'model': 'cursor-agent',
                'review': review_text,
                'timestamp': datetime.now().isoformat()
            }
            
        except subprocess.TimeoutExpired:
            self.logger.error("cursor-agent timed out")
            return {
                'success': False,
                'model': 'cursor-agent',
                'error': f'Timeout after {self.timeout} seconds'
            }
        except Exception as e:
            self.logger.error(f"Cursor Agent review failed: {e}")
            return {
                'success': False,
                'model': 'cursor-agent',
                'error': str(e)
            }
    
    def _build_review_prompt(self, pr_data: Dict) -> str:
        """Build review prompt for Cursor Agent"""
        return f"""Review this Pull Request thoroughly and provide expert feedback.

PR Information:
- Title: {pr_data['title']}
- Author: {pr_data['author']}
- Description: {pr_data.get('description', 'No description')}
- Files Changed: {pr_data.get('files_changed', 0)}

Code Changes:
{pr_data.get('diff', 'No diff available')}

Provide a comprehensive review covering:
1. **Critical Issues**: Bugs, security vulnerabilities, breaking changes
2. **Code Quality**: Readability, maintainability, design patterns
3. **Performance**: Potential optimizations or bottlenecks
4. **Best Practices**: Language-specific recommendations
5. **Suggestions**: Specific improvements with code examples where helpful
6. **Approval**: Approve / Request Changes / Comment

Be concise, actionable, and professional."""


class ReviewSummarizer:
    """Summarizes multiple model reviews into one unified review"""
    
    def __init__(self, config: Dict, circuit_reviewer: CircuITReviewer, 
                 phi4_reviewer: LocalPhi4Reviewer, cursor_agent_reviewer: CursorAgentReviewer):
        self.config = config
        self.summarizer_model = config['summarizer']['model']
        self.include_individual = config['summarizer']['include_individual_reviews']
        
        self.circuit = circuit_reviewer
        self.phi4 = phi4_reviewer
        self.cursor_agent = cursor_agent_reviewer
        self.logger = logging.getLogger('ReviewSummarizer')
    
    def summarize_reviews(self, pr_data: Dict, reviews: List[Dict]) -> Dict:
        """Summarize all reviews into one unified review"""
        successful_reviews = [r for r in reviews if r.get('success')]
        
        if not successful_reviews:
            return {
                'success': False,
                'error': 'No successful reviews to summarize'
            }
        
        # Build summary prompt
        prompt = self._build_summary_prompt(pr_data, successful_reviews)
        
        # Use the configured summarizer model
        summary_result = self._generate_summary(prompt)
        
        if summary_result and summary_result.get('success'):
            return {
                'success': True,
                'summary': summary_result['review'],
                'models_used': [r['model'] for r in successful_reviews],
                'summarizer_model': self.summarizer_model,
                'individual_reviews': successful_reviews if self.include_individual else None,
                'timestamp': datetime.now().isoformat()
            }
        
        return {'success': False, 'error': 'Failed to generate summary'}
    
    def _build_summary_prompt(self, pr_data: Dict, reviews: List[Dict]) -> str:
        """Build prompt for summarizing reviews"""
        models_used = [r['model'] for r in reviews]
        
        reviews_text = ""
        for i, review in enumerate(reviews, 1):
            reviews_text += f"\n\n### Review {i} (from {review['model']}):\n"
            reviews_text += review['review']
        
        return f"""You are tasked with creating a unified code review by synthesizing multiple AI model reviews.

PR Information:
- Title: {pr_data['title']}
- Author: {pr_data['author']}

The following models reviewed this PR: {', '.join(models_used)}

{reviews_text}

Create a comprehensive UNIFIED review that:
1. Synthesizes insights from all models
2. Highlights consensus points (what multiple models agree on)
3. Includes unique insights from individual models
4. Resolves any conflicting opinions
5. Provides clear, actionable recommendations

Format your response as:

## 🤖 GenAI Code Review

**Models Used:** {', '.join(models_used)}

### Summary
[Brief overview]

### Consensus Findings
[Issues all/most models agreed on]

### Critical Issues
[Highest priority items]

### Code Quality
[Quality assessment]

### Recommendations
[Specific actionable items]

### Approval Status
[Approve / Request Changes / Comment]

Be concise, professional, and actionable."""
    
    def _generate_summary(self, prompt: str) -> Optional[Dict]:
        """Generate summary using the configured model"""
        if self.summarizer_model == 'phi4' and self.phi4.enabled:
            return self._summarize_with_phi4(prompt)
        elif self.summarizer_model == 'cursor-agent' and self.cursor_agent.enabled:
            return self._summarize_with_cursor_agent(prompt)
        else:
            return self._summarize_with_circuit(prompt, self.summarizer_model)
    
    def _summarize_with_phi4(self, prompt: str) -> Optional[Dict]:
        """Summarize using PHI-4"""
        try:
            payload = {
                "model": "phi4",
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.3, "num_predict": 3000}
            }
            
            response = requests.post(
                f"{self.phi4.ollama_url}/api/generate",
                json=payload,
                timeout=180
            )
            response.raise_for_status()
            
            result = response.json()
            return {
                'success': True,
                'review': result.get('response', ''),
                'model': 'phi4'
            }
        except Exception as e:
            self.logger.error(f"PHI-4 summarization failed: {e}")
            return None
    
    def _summarize_with_cursor_agent(self, prompt: str) -> Optional[Dict]:
        """Summarize using Cursor Agent"""
        try:
            result = subprocess.run(
                ['cursor-agent', '-p', prompt],
                capture_output=True,
                text=True,
                timeout=180
            )
            
            if result.returncode == 0:
                return {
                    'success': True,
                    'review': result.stdout.strip(),
                    'model': 'cursor-agent'
                }
            return None
        except Exception as e:
            self.logger.error(f"Cursor Agent summarization failed: {e}")
            return None
    
    def _summarize_with_circuit(self, prompt: str, model: str) -> Optional[Dict]:
        """Summarize using CircuIT model"""
        if not self.circuit.get_access_token():
            return None
        
        try:
            endpoint = f"{self.circuit.api_base}/{model}/chat/completions"
            
            headers = {
                "Content-Type": "application/json",
                "api-key": self.circuit.access_token
            }
            
            payload = {
                "messages": [
                    {"role": "system", "content": "You are an expert at synthesizing code reviews."},
                    {"role": "user", "content": prompt}
                ],
                "user": json.dumps({"appkey": self.circuit.app_key}),
                "temperature": 0.3
            }
            
            response = requests.post(endpoint, headers=headers, json=payload, timeout=180)
            response.raise_for_status()
            
            result = response.json()
            if 'choices' in result and len(result['choices']) > 0:
                return {
                    'success': True,
                    'review': result['choices'][0]['message']['content'],
                    'model': model
                }
            return None
            
        except Exception as e:
            self.logger.error(f"CircuIT summarization failed: {e}")
            return None


# Continue in next file part...

