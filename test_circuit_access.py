#!/usr/bin/env python3
"""
Cisco CircuIT API Access Test
Simple script to verify your CircuIT API credentials and access
"""

import os
import sys
import json
import base64
import requests
from datetime import datetime


class CircuITAPITester:
    """Test CircuIT API access and credentials"""
    
    def __init__(self, client_id, client_secret, app_key):
        """Initialize with credentials"""
        self.client_id = client_id
        self.client_secret = client_secret
        self.app_key = app_key
        self.access_token = None
        
        # API endpoints
        self.token_url = "https://id.cisco.com/oauth2/default/v1/token"
        self.api_base = "https://chat-ai.cisco.com/openai/deployments"
    
    def test_step_1_credentials(self):
        """Step 1: Verify credentials format"""
        print("\n" + "="*70)
        print("STEP 1: Verifying Credentials Format")
        print("="*70)
        
        issues = []
        
        # Check if credentials are provided
        if not self.client_id or self.client_id == 'your_client_id_here':
            issues.append("❌ Client ID not set or still placeholder")
        else:
            print(f"✅ Client ID: {self.client_id[:20]}...")
        
        if not self.client_secret or self.client_secret == 'your_client_secret_here':
            issues.append("❌ Client Secret not set or still placeholder")
        else:
            print(f"✅ Client Secret: {self.client_secret[:20]}...")
        
        if not self.app_key or self.app_key == 'your_app_key_here':
            issues.append("❌ App Key not set or still placeholder")
        else:
            print(f"✅ App Key: {self.app_key}")
        
        if issues:
            print("\n⚠️  Issues found:")
            for issue in issues:
                print(f"   {issue}")
            return False
        
        print("\n✅ All credentials provided!")
        return True
    
    def test_step_2_network(self):
        """Step 2: Test network connectivity"""
        print("\n" + "="*70)
        print("STEP 2: Testing Network Connectivity")
        print("="*70)
        
        endpoints = {
            "Okta Token Service": "https://id.cisco.com",
            "CircuIT API": "https://chat-ai.cisco.com"
        }
        
        all_ok = True
        for name, url in endpoints.items():
            try:
                response = requests.get(url, timeout=5)
                print(f"✅ {name}: Reachable ({response.status_code})")
            except requests.exceptions.RequestException as e:
                print(f"❌ {name}: Not reachable - {e}")
                all_ok = False
        
        if not all_ok:
            print("\n⚠️  Network connectivity issues detected")
            print("   Make sure you're connected to Cisco VPN if working remotely")
        
        return all_ok
    
    def test_step_3_token(self):
        """Step 3: Obtain OAuth2 access token"""
        print("\n" + "="*70)
        print("STEP 3: Obtaining OAuth2 Access Token")
        print("="*70)
        
        try:
            # Encode credentials
            credentials = f"{self.client_id}:{self.client_secret}"
            encoded = base64.b64encode(credentials.encode('utf-8')).decode('utf-8')
            
            # Prepare request
            headers = {
                "Accept": "*/*",
                "Content-Type": "application/x-www-form-urlencoded",
                "Authorization": f"Basic {encoded}"
            }
            
            payload = "grant_type=client_credentials"
            
            print("📤 Requesting access token from Okta...")
            response = requests.post(self.token_url, headers=headers, data=payload, timeout=10)
            
            if response.status_code == 200:
                token_data = response.json()
                self.access_token = token_data.get('access_token')
                expires_in = token_data.get('expires_in', 'unknown')
                
                print(f"✅ Access token obtained successfully!")
                print(f"   Token preview: {self.access_token[:30]}...")
                print(f"   Expires in: {expires_in} seconds (~{int(expires_in)//60} minutes)")
                return True
            else:
                print(f"❌ Failed to obtain token")
                print(f"   Status: {response.status_code}")
                print(f"   Response: {response.text}")
                
                if response.status_code == 401:
                    print("\n💡 Hint: Your credentials may be incorrect")
                elif response.status_code == 403:
                    print("\n💡 Hint: Your credentials may not have API access")
                
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            return False
    
    def test_step_4_api_call(self, model="gpt-4o-mini"):
        """Step 4: Test actual API call"""
        print("\n" + "="*70)
        print(f"STEP 4: Testing API Call (Model: {model})")
        print("="*70)
        
        if not self.access_token:
            print("❌ No access token available. Cannot test API.")
            return False
        
        try:
            endpoint = f"{self.api_base}/{model}/chat/completions"
            
            headers = {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "api-key": self.access_token
            }
            
            payload = {
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a helpful assistant."
                    },
                    {
                        "role": "user",
                        "content": "Reply with exactly: 'CircuIT API test successful!'"
                    }
                ],
                "user": json.dumps({"appkey": self.app_key}),
                "stop": ["<|im_end|>"]
            }
            
            print(f"📤 Sending test request to {model}...")
            response = requests.post(endpoint, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                
                if 'choices' in result and len(result['choices']) > 0:
                    message = result['choices'][0]['message']['content']
                    print(f"✅ API call successful!")
                    print(f"   Response: {message}")
                    
                    if 'usage' in result:
                        usage = result['usage']
                        print(f"   Tokens used: {usage.get('total_tokens', 0)} "
                              f"(prompt: {usage.get('prompt_tokens', 0)}, "
                              f"completion: {usage.get('completion_tokens', 0)})")
                    
                    return True
                else:
                    print(f"❌ Unexpected response format")
                    print(f"   Response: {json.dumps(result, indent=2)}")
                    return False
            else:
                print(f"❌ API call failed")
                print(f"   Status: {response.status_code}")
                print(f"   Response: {response.text}")
                
                if response.status_code == 401:
                    print("\n💡 Hint: Token may have expired or is invalid")
                elif response.status_code == 403:
                    print("\n💡 Hint: You may not have access to this model")
                elif response.status_code == 404:
                    print(f"\n💡 Hint: Model '{model}' may not exist or is unavailable")
                
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {e}")
            return False
    
    def test_step_5_available_models(self):
        """Step 5: Test multiple models to see which ones you have access to"""
        print("\n" + "="*70)
        print("STEP 5: Testing Available Models")
        print("="*70)
        
        # Free tier models to test
        models_to_test = [
            ("gpt-4o-mini", "Fast, efficient, free tier"),
            ("gpt-4o", "Powerful, free tier"),
            ("gpt-4.1", "Latest, 1M token context, free tier")
        ]
        
        print("Testing which models you have access to...\n")
        
        results = []
        for model, description in models_to_test:
            print(f"Testing {model} ({description})...")
            
            try:
                endpoint = f"{self.api_base}/{model}/chat/completions"
                
                headers = {
                    "Content-Type": "application/json",
                    "api-key": self.access_token
                }
                
                payload = {
                    "messages": [
                        {"role": "user", "content": "Hi"}
                    ],
                    "user": json.dumps({"appkey": self.app_key}),
                    "stop": ["<|im_end|>"]
                }
                
                response = requests.post(endpoint, headers=headers, json=payload, timeout=20)
                
                if response.status_code == 200:
                    results.append((model, "✅ Available", description))
                    print(f"  ✅ {model} is available!\n")
                else:
                    results.append((model, "❌ Not available", f"Status: {response.status_code}"))
                    print(f"  ❌ {model} not available (Status: {response.status_code})\n")
                    
            except Exception as e:
                results.append((model, "❌ Error", str(e)))
                print(f"  ❌ Error testing {model}: {e}\n")
        
        # Summary
        print("="*70)
        print("MODEL AVAILABILITY SUMMARY")
        print("="*70)
        for model, status, info in results:
            print(f"{model:20} {status:20} {info}")
        
        available_count = sum(1 for _, status, _ in results if "Available" in status)
        print(f"\n✅ You have access to {available_count}/{len(models_to_test)} tested models")
        
        return available_count > 0
    
    def run_all_tests(self):
        """Run complete test suite"""
        print("\n" + "="*70)
        print("🚀 CISCO CIRCUIT API ACCESS TEST")
        print("="*70)
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        results = {}
        
        # Run all test steps
        results['credentials'] = self.test_step_1_credentials()
        
        if not results['credentials']:
            print("\n❌ Test stopped: Fix credential issues first")
            return False
        
        results['network'] = self.test_step_2_network()
        results['token'] = self.test_step_3_token()
        
        if not results['token']:
            print("\n❌ Test stopped: Cannot obtain access token")
            self._print_final_summary(results, success=False)
            return False
        
        results['api_call'] = self.test_step_4_api_call()
        results['models'] = self.test_step_5_available_models()
        
        # Final summary
        success = all(results.values())
        self._print_final_summary(results, success)
        
        return success
    
    def _print_final_summary(self, results, success):
        """Print final test summary"""
        print("\n" + "="*70)
        print("📊 FINAL TEST SUMMARY")
        print("="*70)
        
        for step, passed in results.items():
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"{step.upper():20} {status}")
        
        print("="*70)
        
        if success:
            print("🎉 SUCCESS! Your CircuIT API access is fully configured!")
            print("\nYou can now:")
            print("  • Use CircuIT models for PR reviews")
            print("  • Integrate with multi-model review system")
            print("  • Build production automation")
        else:
            print("⚠️  PARTIAL SUCCESS or FAILURE")
            print("\nNext steps:")
            print("  • Review failed steps above")
            print("  • Check credentials and network access")
            print("  • Contact CircuIT API support if needed")
        
        print("="*70)


def main():
    """Main function"""
    print("🔐 Cisco CircuIT API Access Tester\n")
    
    # Load credentials from environment
    client_id = os.environ.get('CISCO_CLIENT_ID')
    client_secret = os.environ.get('CISCO_CLIENT_SECRET')
    app_key = os.environ.get('CISCO_APP_KEY')
    
    # If not in environment, prompt user
    if not all([client_id, client_secret, app_key]):
        print("⚠️  Credentials not found in environment variables")
        print("\nYou can either:")
        print("  1. Set environment variables:")
        print("     export CISCO_CLIENT_ID='your_id'")
        print("     export CISCO_CLIENT_SECRET='your_secret'")
        print("     export CISCO_APP_KEY='your_key'")
        print("\n  2. Enter them now (not recommended for production)\n")
        
        choice = input("Enter credentials now? (y/n): ").strip().lower()
        
        if choice == 'y':
            client_id = input("Client ID: ").strip()
            client_secret = input("Client Secret: ").strip()
            app_key = input("App Key: ").strip()
        else:
            print("\n❌ Cannot proceed without credentials")
            sys.exit(1)
    else:
        print("✅ Credentials loaded from environment variables\n")
    
    # Create tester and run
    tester = CircuITAPITester(client_id, client_secret, app_key)
    success = tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

