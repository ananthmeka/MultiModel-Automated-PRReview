#!/usr/bin/env python3
"""
PR Tracking System
Tracks which PRs have been reviewed to avoid duplicate reviews
"""

import json
import logging
from pathlib import Path
from typing import Set
from datetime import datetime


class PRTracker:
    """Tracks reviewed PRs to avoid duplicates"""
    
    def __init__(self, tracking_file: str = "./reviewed_prs.json", enabled: bool = True):
        """
        Initialize PR tracker
        
        Args:
            tracking_file: Path to tracking file
            enabled: Whether tracking is enabled
        """
        self.tracking_file = Path(tracking_file)
        self.enabled = enabled
        self.reviewed_prs: Set[int] = set()
        self.logger = logging.getLogger('PRTracker')
        
        if self.enabled:
            self._load_tracking_data()
    
    def _load_tracking_data(self):
        """Load tracking data from file"""
        if self.tracking_file.exists():
            try:
                with open(self.tracking_file, 'r') as f:
                    data = json.load(f)
                    self.reviewed_prs = set(data.get('reviewed_prs', []))
                    self.logger.info(f"Loaded {len(self.reviewed_prs)} reviewed PRs from tracking file")
            except Exception as e:
                self.logger.error(f"Error loading tracking data: {e}")
                self.reviewed_prs = set()
        else:
            self.logger.info("No tracking file found, starting fresh")
    
    def _save_tracking_data(self):
        """Save tracking data to file"""
        try:
            data = {
                'reviewed_prs': list(self.reviewed_prs),
                'last_updated': datetime.now().isoformat()
            }
            
            # Ensure directory exists
            self.tracking_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.tracking_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            self.logger.debug(f"Saved {len(self.reviewed_prs)} reviewed PRs to tracking file")
            
        except Exception as e:
            self.logger.error(f"Error saving tracking data: {e}")
    
    def is_reviewed(self, pr_number: int) -> bool:
        """
        Check if a PR has been reviewed
        
        Args:
            pr_number: PR number
            
        Returns:
            True if PR has been reviewed, False otherwise
        """
        if not self.enabled:
            return False
        
        return pr_number in self.reviewed_prs
    
    def mark_as_reviewed(self, pr_number: int):
        """
        Mark a PR as reviewed
        
        Args:
            pr_number: PR number
        """
        if not self.enabled:
            return
        
        self.reviewed_prs.add(pr_number)
        self._save_tracking_data()
        self.logger.info(f"Marked PR #{pr_number} as reviewed")
    
    def filter_unreviewed(self, prs: list) -> list:
        """
        Filter out already reviewed PRs
        
        Args:
            prs: List of PR dictionaries
            
        Returns:
            List of unreviewed PRs
        """
        if not self.enabled:
            return prs
        
        unreviewed = []
        for pr in prs:
            pr_number = pr['number']
            if not self.is_reviewed(pr_number):
                unreviewed.append(pr)
            else:
                self.logger.info(f"Skipping PR #{pr_number} (already reviewed)")
        
        return unreviewed
    
    def clear_tracking(self):
        """Clear all tracking data"""
        self.reviewed_prs.clear()
        self._save_tracking_data()
        self.logger.info("Cleared all tracking data")
    
    def get_stats(self) -> dict:
        """Get tracking statistics"""
        return {
            'total_reviewed': len(self.reviewed_prs),
            'tracking_enabled': self.enabled,
            'tracking_file': str(self.tracking_file)
        }

