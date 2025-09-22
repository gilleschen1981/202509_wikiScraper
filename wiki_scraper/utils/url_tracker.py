"""
URL tracking utility for preventing duplicate scraping
"""
import json
import os
from datetime import datetime, timedelta
from typing import Dict, Set

from config import get_url_tracking_file, get_output_dir, SCRAPE_CONFIG


class URLTracker:
    """Tracks scraped URLs and prevents duplicate scraping within time window"""

    def __init__(self, wiki_name: str):
        self.wiki_name = wiki_name
        self.tracking_file = get_url_tracking_file(wiki_name)
        self.scraped_urls: Dict[str, str] = {}  # URL -> timestamp
        self.rescrape_delay_hours = SCRAPE_CONFIG['rescrape_delay_hours']

        # Ensure output directory exists
        os.makedirs(get_output_dir(wiki_name), exist_ok=True)

        # Load existing tracking data
        self._load_tracking_data()

    def _load_tracking_data(self):
        """Load existing URL tracking data from JSON file"""
        if os.path.exists(self.tracking_file):
            try:
                with open(self.tracking_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if 'scraped_urls' in data:
                        self.scraped_urls = data['scraped_urls']
                    print(f"Loaded {len(self.scraped_urls)} tracked URLs for {self.wiki_name}")
            except Exception as e:
                print(f"Error loading tracking data for {self.wiki_name}: {e}")
                self.scraped_urls = {}

    def save_tracking_data(self):
        """Save URL tracking data to JSON file"""
        try:
            tracking_data = {
                'wiki_name': self.wiki_name,
                'last_updated': datetime.now().isoformat(),
                'total_urls': len(self.scraped_urls),
                'scraped_urls': self.scraped_urls
            }

            with open(self.tracking_file, 'w', encoding='utf-8') as f:
                json.dump(tracking_data, f, indent=2, ensure_ascii=False)

            print(f"Saved tracking data for {self.wiki_name}: {len(self.scraped_urls)} URLs")
        except Exception as e:
            print(f"Error saving tracking data for {self.wiki_name}: {e}")

    def should_scrape_url(self, url: str) -> bool:
        """
        Check if URL should be scraped based on last scrape time

        Args:
            url: The URL to check

        Returns:
            True if URL should be scraped, False otherwise
        """
        # Clean URL (remove fragments and query params for tracking)
        clean_url = url.split('#')[0].split('?')[0]

        if clean_url not in self.scraped_urls:
            return True

        # Check if enough time has passed since last scrape
        try:
            last_scraped = datetime.fromisoformat(self.scraped_urls[clean_url])
            time_diff = datetime.now() - last_scraped
            return time_diff > timedelta(hours=self.rescrape_delay_hours)
        except (ValueError, TypeError):
            # If we can't parse the timestamp, allow re-scraping
            return True

    def record_scraped_url(self, url: str):
        """
        Record that a URL has been scraped

        Args:
            url: The URL that was scraped
        """
        # Clean URL (remove fragments and query params for tracking)
        clean_url = url.split('#')[0].split('?')[0]
        self.scraped_urls[clean_url] = datetime.now().isoformat()

    def get_stats(self) -> Dict:
        """Get statistics about tracked URLs"""
        now = datetime.now()
        recent_count = 0
        old_count = 0

        for timestamp_str in self.scraped_urls.values():
            try:
                timestamp = datetime.fromisoformat(timestamp_str)
                if now - timestamp <= timedelta(hours=self.rescrape_delay_hours):
                    recent_count += 1
                else:
                    old_count += 1
            except (ValueError, TypeError):
                old_count += 1

        return {
            'total_urls': len(self.scraped_urls),
            'recent_urls': recent_count,
            'old_urls': old_count,
            'wiki_name': self.wiki_name
        }