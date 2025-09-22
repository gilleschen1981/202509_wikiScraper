#!/usr/bin/env python3
"""
Main entry point for the wiki scraper
"""
import argparse
import os
import sys
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from config import WIKI_ENTRIES, SCRAPY_SETTINGS
from wiki_scraper.spiders.wiki_spider import WikiSpider


def main():
    """Main function to run the wiki scraper"""
    parser = argparse.ArgumentParser(description='Wiki Scraper for Confluence wikis')
    parser.add_argument(
        '--wiki',
        type=str,
        choices=list(WIKI_ENTRIES.keys()) + ['all'],
        default='all',
        help='Wiki to scrape (default: all)'
    )
    parser.add_argument(
        '--max-pages',
        type=int,
        default=0,
        help='Maximum pages to scrape per wiki (0 = unlimited)'
    )
    parser.add_argument(
        '--delay',
        type=float,
        default=1.0,
        help='Delay between requests in seconds (default: 1.0)'
    )
    parser.add_argument(
        '--pdf',
        action='store_true',
        help='Convert pages to PDF (requires weasyprint or pdfkit)'
    )
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show statistics about tracked URLs'
    )

    args = parser.parse_args()

    # Validate cookie file exists
    if not os.path.exists('cookie.json'):
        print("ERROR: cookie.json file not found!")
        print("Please create a cookie.json file with authentication cookies.")
        sys.exit(1)

    # Show statistics if requested
    if args.stats:
        show_stats()
        return

    # Update configuration based on arguments
    if args.max_pages > 0:
        SCRAPY_SETTINGS['max_pages_per_wiki'] = args.max_pages

    if args.pdf:
        SCRAPY_SETTINGS['convert_to_pdf'] = True

    if args.delay != 1.0:
        SCRAPY_SETTINGS['DOWNLOAD_DELAY'] = args.delay

    # Setup Scrapy settings
    settings = get_project_settings()
    settings.update(SCRAPY_SETTINGS)

    # Create crawler process
    process = CrawlerProcess(settings)

    # Add spider(s) to process
    if args.wiki == 'all':
        print("Starting scraper for all wikis...")
        process.crawl(WikiSpider)
    else:
        print(f"Starting scraper for wiki: {args.wiki}")
        process.crawl(WikiSpider, wiki_name=args.wiki)

    # Start scraping
    process.start()


def show_stats():
    """Show statistics about tracked URLs"""
    from wiki_scraper.utils.url_tracker import URLTracker

    print("\n=== Wiki Scraper Statistics ===\n")

    total_urls = 0
    for wiki_name in WIKI_ENTRIES.keys():
        tracker = URLTracker(wiki_name)
        stats = tracker.get_stats()

        print(f"Wiki: {wiki_name}")
        print(f"  Total URLs tracked: {stats['total_urls']}")
        print(f"  Recent URLs (within 24h): {stats['recent_urls']}")
        print(f"  Older URLs: {stats['old_urls']}")
        print()

        total_urls += stats['total_urls']

    print(f"Total URLs across all wikis: {total_urls}")


if __name__ == '__main__':
    main()