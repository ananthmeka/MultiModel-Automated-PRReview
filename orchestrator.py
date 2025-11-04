#!/usr/bin/env python3
"""
Main Orchestrator - Coordinates the entire multi-model PR review system
"""

import time
import logging
from datetime import datetime
from typing import List, Dict, Optional

from multi_model_pr_reviewer import (
    ConfigManager, CircuITReviewer, LocalPhi4Reviewer, CursorAgentReviewer, ReviewSummarizer
)
from pr_handlers import GitHubPRFetcher, PostProcessor
from pr_tracker import PRTracker


class PRReviewOrchestrator:
    """Main orchestrator for the PR review system"""
    
    def __init__(self, config_file="review_config.yaml"):
        # Setup logging
        self.setup_logging()
        self.logger = logging.getLogger('Orchestrator')
        
        # Load configuration
        self.config_manager = ConfigManager(config_file)
        self.config = self.config_manager.config
        
        # Initialize components
        self.logger.info("Initializing components...")
        self.github = GitHubPRFetcher(self.config)
        self.circuit = CircuITReviewer(self.config)
        self.phi4 = LocalPhi4Reviewer(self.config)
        self.cursor_agent = CursorAgentReviewer(self.config)
        self.summarizer = ReviewSummarizer(self.config, self.circuit, self.phi4, self.cursor_agent)
        self.post_processor = PostProcessor(self.config, self.github)
        
        # Initialize PR tracker
        tracking_config = self.config['review_frequency']['tracking']
        self.tracker = PRTracker(
            tracking_file=tracking_config['tracking_file'],
            enabled=tracking_config['enabled']
        )
        
        # Track processed PRs (for watch mode)
        self.processed_prs = set()
        
        self.logger.info("Orchestrator initialized")
    
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('pr_review.log'),
                logging.StreamHandler()
            ]
        )
    
    def run(self):
        """Main entry point - run in configured mode"""
        mode = self.config['mode']['type']
        
        print("="*80)
        print("🚀 MULTI-MODEL PR REVIEW SYSTEM")
        print("="*80)
        print(f"Mode: {mode.upper()}")
        print(f"Repository: {self.config['github']['repo_owner']}/{self.config['github']['repo_name']}")
        
        # Show configuration summary
        pr_selection = self.config['mode'].get('pr_selection', {})
        sort_by = pr_selection.get('sort_by', 'updated')
        max_age = pr_selection.get('max_age_days', 30)
        print(f"PR Selection: Sort by '{sort_by}' (max age: {max_age} days)")
        
        review_freq = self.config['review_frequency']['trigger']
        print(f"Review Frequency: {review_freq}")
        
        if mode == 'singlestep':
            selection_method = self.config['mode']['singlestep']['selection_method']
            print(f"Selection Method: {selection_method}")
        
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        print()
        
        # Check model availability
        self._check_models()
        print()
        
        if mode == 'watch':
            self.run_watch_mode()
        elif mode == 'singlestep':
            self.run_singlestep_mode()
        else:
            self.logger.error(f"Unknown mode: {mode}")
            print(f"❌ Unknown mode: {mode}. Use 'watch' or 'singlestep'")
    
    def _check_models(self):
        """Check which models are available"""
        print("🔍 Checking model availability...")
        
        # Check PHI-4
        if self.phi4.enabled:
            if self.phi4.check_available():
                print("  ✅ PHI-4 (Local): Available")
            else:
                print("  ⚠️  PHI-4 (Local): Not available")
        else:
            print("  ⏭️  PHI-4 (Local): Disabled")
        
        # Check Cursor Agent
        if self.cursor_agent.enabled:
            if self.cursor_agent.check_available():
                print("  ✅ Cursor AI Agent: Available")
            else:
                print("  ⚠️  Cursor AI Agent: Not available (install: npm install -g cursor-agent)")
        else:
            print("  ⏭️  Cursor AI Agent: Disabled")
        
        # Check CircuIT models
        if self.circuit.get_access_token():
            print("  ✅ CircuIT: Connected")
            for model_config in self.circuit.models:
                print(f"  ✅ CircuIT {model_config['name']}: Enabled")
        else:
            print("  ❌ CircuIT: Authentication failed")
    
    def run_watch_mode(self):
        """Watch mode - continuously monitor for PR updates"""
        poll_interval = self.config['mode']['watch']['poll_interval']
        
        print(f"👀 Watch Mode Active (polling every {poll_interval}s)")
        print("Press Ctrl+C to stop")
        print()
        
        try:
            while True:
                self.logger.info("Checking for updated PRs...")
                
                # Get recent PRs
                prs = self.github.get_recent_prs(minutes=5)
                
                # Process new PRs only
                for pr in prs:
                    pr_id = pr['number']
                    if pr_id not in self.processed_prs:
                        print(f"\n🆕 New PR detected: #{pr_id}")
                        self.process_pr(pr_id)
                        self.processed_prs.add(pr_id)
                
                # Wait before next poll
                time.sleep(poll_interval)
                
        except KeyboardInterrupt:
            print("\n\n⏹️  Watch mode stopped by user")
            self.logger.info("Watch mode stopped")
    
    def run_singlestep_mode(self):
        """SingleStep mode - process PRs based on configured selection method"""
        singlestep_config = self.config['mode']['singlestep']
        selection_method = singlestep_config['selection_method']
        
        print(f"⚡ SingleStep Mode: {selection_method.upper()} selection")
        print()
        
        # Get PRs based on selection method
        if selection_method == "time":
            lookback = singlestep_config['time']['lookback_minutes']
            print(f"   Looking for PRs from last {lookback} minutes")
            prs = self.github.get_recent_prs(minutes=lookback)
            
        elif selection_method == "latest":
            count = singlestep_config['latest']['count']
            print(f"   Selecting latest {count} PR(s)")
            prs = self.github.get_latest_n_prs(count)
            
        elif selection_method == "specific":
            pr_numbers = singlestep_config['specific']['pr_numbers']
            print(f"   Loading specific PRs: {pr_numbers}")
            prs = self.github.get_specific_prs(pr_numbers)
            
        else:
            print(f"❌ Unknown selection method: {selection_method}")
            return
        
        if not prs:
            print("\n📭 No PRs found to review")
            return
        
        # Filter out already reviewed PRs (if tracking is enabled)
        review_frequency = self.config['review_frequency']['trigger']
        if review_frequency == "on_create":
            prs = self.tracker.filter_unreviewed(prs)
            if not prs:
                print("\n✓ All PRs have already been reviewed (on_create mode)")
                return
        
        print(f"\n📝 Reviewing {len(prs)} PR(s)")
        print()
        
        # Process each PR
        for pr in prs:
            self.process_pr(pr['number'])
            print()
        
        print("="*80)
        print("✅ SingleStep mode completed")
        print("="*80)
    
    def process_pr(self, pr_number: int):
        """Process a single PR through the complete review pipeline"""
        try:
            print(f"\n{'='*80}")
            print(f"Processing PR #{pr_number}")
            print(f"{'='*80}")
            
            # Step 1: Fetch PR details
            print("📥 Fetching PR details...")
            pr_data = self.github.get_pr_details(pr_number)
            
            if not pr_data:
                print(f"❌ Failed to fetch PR #{pr_number}")
                return
            
            print(f"  Title: {pr_data['title']}")
            print(f"  Author: {pr_data['author']}")
            print(f"  Files: {pr_data['files_changed']}")
            print()
            
            # Step 2: Review with all models
            print("🤖 Conducting multi-model review...")
            reviews = self._review_with_all_models(pr_data)
            
            if not reviews:
                print("❌ No successful reviews generated")
                return
            
            successful_reviews = [r for r in reviews if r.get('success')]
            print(f"  ✅ {len(successful_reviews)}/{len(reviews)} models completed successfully")
            print()
            
            # Step 3: Summarize reviews
            print(f"📊 Summarizing reviews (using {self.config['summarizer']['model']})...")
            summary = self.summarizer.summarize_reviews(pr_data, reviews)
            
            if not summary.get('success'):
                print("❌ Failed to generate summary")
                return
            
            print(f"  ✅ Summary generated")
            print()
            
            # Step 4: Post-process
            print("📤 Post-processing...")
            results = self.post_processor.process(pr_data, summary)
            
            # Display results
            if results['saved']:
                print("  ✅ Saved to file")
            if results['displayed']:
                print("  ✅ Displayed in UI")
            if results['emailed']:
                print("  ✅ Email sent")
            if results['posted']:
                print("  ✅ Posted to GitHub")
            
            print()
            print(f"✅ PR #{pr_number} processing completed")
            
            # Mark as reviewed if tracking is enabled
            if self.config['review_frequency']['trigger'] == "on_create":
                self.tracker.mark_as_reviewed(pr_number)
            
        except Exception as e:
            self.logger.error(f"Error processing PR #{pr_number}: {e}")
            print(f"❌ Error processing PR #{pr_number}: {e}")
    
    def _review_with_all_models(self, pr_data: Dict) -> List[Dict]:
        """Review PR with all enabled models"""
        reviews = []
        
        # Review with PHI-4
        if self.phi4.enabled and self.phi4.check_available():
            print("  🔄 PHI-4 reviewing...")
            review = self.phi4.review_pr(pr_data)
            if review:
                reviews.append(review)
                if review.get('success'):
                    print("    ✅ PHI-4 review completed")
                else:
                    print(f"    ❌ PHI-4 review failed: {review.get('error')}")
        
        # Review with Cursor Agent
        if self.cursor_agent.enabled and self.cursor_agent.check_available():
            print("  🔄 Cursor AI Agent reviewing...")
            review = self.cursor_agent.review_pr(pr_data)
            if review:
                reviews.append(review)
                if review.get('success'):
                    print("    ✅ Cursor AI Agent review completed")
                else:
                    print(f"    ❌ Cursor AI Agent review failed: {review.get('error')}")
        
        # Review with CircuIT models
        for model_config in self.circuit.models:
            if model_config['enabled']:
                model_name = model_config['name']
                print(f"  🔄 {model_name} reviewing...")
                
                review = self.circuit.review_pr(pr_data, model_name)
                if review:
                    reviews.append(review)
                    if review.get('success'):
                        print(f"    ✅ {model_name} review completed")
                    else:
                        print(f"    ❌ {model_name} review failed: {review.get('error')}")
        
        return reviews


def main():
    """Main entry point"""
    try:
        orchestrator = PRReviewOrchestrator()
        orchestrator.run()
    except KeyboardInterrupt:
        print("\n\n👋 Shutting down...")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        logging.error(f"Fatal error: {e}", exc_info=True)


if __name__ == "__main__":
    main()

