"""
Wiki spider for scraping wiki pages with authentication
"""
import json
import os
import re
from datetime import datetime, timedelta
from typing import Dict, List, Set
from urllib.parse import urljoin, urlparse

import scrapy
from scrapy import Request
from scrapy.http import Response

from config import (
    WIKI_ENTRIES, BASE_URL, COOKIE_FILE, SCRAPE_CONFIG,
    get_wiki_name_from_url, get_url_tracking_file
)
from wiki_scraper.items import WikiPageItem
from wiki_scraper.utils.url_tracker import URLTracker


class WikiSpider(scrapy.Spider):
    name = 'wiki_spider'
    allowed_domains = ['wiki.dentsplysirona.com']

    def __init__(self, wiki_name=None, *args, **kwargs):
        super(WikiSpider, self).__init__(*args, **kwargs)
        self.wiki_name = wiki_name
        self.cookies = self._load_cookies()
        self.url_trackers: Dict[str, URLTracker] = {}
        self.pages_scraped = 0

        if wiki_name:
            # Single wiki mode
            if wiki_name not in WIKI_ENTRIES:
                raise ValueError(f"Wiki '{wiki_name}' not found in configuration")
            self.start_urls = [WIKI_ENTRIES[wiki_name]]
            self.url_trackers[wiki_name] = URLTracker(wiki_name)
        else:
            # All wikis mode
            self.start_urls = list(WIKI_ENTRIES.values())
            for name in WIKI_ENTRIES.keys():
                self.url_trackers[name] = URLTracker(name)

    def _load_cookies(self) -> Dict:
        """Load cookies from cookie.json file"""
        try:
            with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
                cookies_data = json.load(f)

            # Convert cookie format for scrapy
            cookies = {}
            if isinstance(cookies_data, list):
                # Cookie format: [{"name": "...", "value": "...", "domain": "..."}, ...]
                for cookie in cookies_data:
                    if 'name' in cookie and 'value' in cookie:
                        cookies[cookie['name']] = cookie['value']
            elif isinstance(cookies_data, dict):
                # Simple key-value format
                cookies = cookies_data

            self.logger.info(f"Loaded {len(cookies)} cookies from {COOKIE_FILE}")
            return cookies
        except Exception as e:
            self.logger.error(f"Failed to load cookies: {e}")
            return {}

    def start_requests(self):
        """Generate initial requests with cookies"""
        for url in self.start_urls:
            yield Request(
                url=url,
                cookies=self.cookies,
                callback=self.parse,
                meta={'wiki_name': get_wiki_name_from_url(url)}
            )

    def parse(self, response: Response):
        """Parse wiki page and extract content and links"""
        wiki_name = response.meta['wiki_name']
        url_tracker = self.url_trackers[wiki_name]

        # Check if we should scrape this URL
        if not url_tracker.should_scrape_url(response.url):
            self.logger.info(f"Skipping {response.url} - already scraped recently")
            return

        # Extract page content
        item = WikiPageItem()
        item['url'] = response.url
        item['wiki_name'] = wiki_name
        item['scraped_at'] = datetime.now().isoformat()

        # Extract title
        title = response.css('title::text').get()
        if title:
            item['title'] = title.strip()
        else:
            item['title'] = 'No Title'

        # Extract main content
        content_selectors = [
            '#main-content',
            '.wiki-content',
            '.pageSection',
            'body'
        ]

        content = None
        for selector in content_selectors:
            content = response.css(selector).get()
            if content:
                break

        if content:
            item['content'] = content
        else:
            item['content'] = response.text

        # Record the URL as scraped
        url_tracker.record_scraped_url(response.url)
        self.pages_scraped += 1

        # Update tracking file every N pages
        if self.pages_scraped % SCRAPE_CONFIG['update_frequency'] == 0:
            url_tracker.save_tracking_data()
            self.logger.info(f"Updated tracking file for {wiki_name} - {self.pages_scraped} pages scraped")

        yield item

        # Extract and follow links within the same wiki
        wiki_base_pattern = f"/display/{wiki_name}/"

        # Find all links that belong to the same wiki
        links = response.css('a::attr(href)').getall()

        for link in links:
            if not link:
                continue

            # Convert relative URLs to absolute
            full_url = urljoin(response.url, link)

            # Check if link belongs to the same wiki
            if wiki_base_pattern in full_url and full_url.startswith(BASE_URL):
                # Remove any fragment identifiers and query parameters for tracking
                clean_url = full_url.split('#')[0].split('?')[0]

                if not url_tracker.should_scrape_url(clean_url):
                    continue

                # Check max pages limit
                if (SCRAPE_CONFIG['max_pages_per_wiki'] > 0 and
                    len(url_tracker.scraped_urls) >= SCRAPE_CONFIG['max_pages_per_wiki']):
                    self.logger.info(f"Reached max pages limit for {wiki_name}")
                    continue

                yield Request(
                    url=full_url,
                    cookies=self.cookies,
                    callback=self.parse,
                    meta={'wiki_name': wiki_name}
                )

    def closed(self, reason):
        """Called when spider is closed - save all tracking data"""
        for wiki_name, tracker in self.url_trackers.items():
            tracker.save_tracking_data()
            self.logger.info(f"Final save for {wiki_name} - {len(tracker.scraped_urls)} URLs tracked")

        self.logger.info(f"Spider closed: {reason}. Total pages scraped: {self.pages_scraped}")