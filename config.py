"""
Configuration file for wiki scraper
"""
import os
from typing import Dict, List

# Wiki entry points configuration
# Key: wiki name (extracted from URL), Value: wiki entry URL
WIKI_ENTRIES: Dict[str, str] = {
    'LIGAL': 'https://wiki.dentsplysirona.com/display/LIGAL/Architecture+Lightning+Home',
    'KNOW': 'https://wiki.dentsplysirona.com/display/KNOW/Knowledge+Home',
    'DSCWA': 'https://wiki.dentsplysirona.com/display/DSCWA/Intent+Based+System+Homepage',
    'DSCDCMS': 'https://wiki.dentsplysirona.com/display/DSCDCMS/DS+Core+DCM+Storage+Home',
    'LIGPEN': 'https://wiki.dentsplysirona.com/display/LIGPEN/Order+and+Payment',
    'LIG':'https://wiki.dentsplysirona.com/display/LIG/DS+Core+Foundation+-+Home',
    'TPOOK': 'https://wiki.dentsplysirona.com/display/TPOOK/Own+Our+Knowledge+Home',
}

# Base URL for the wiki site
BASE_URL = 'https://wiki.dentsplysirona.com'

# Cookie file path
COOKIE_FILE = 'cookie.json'

# Output directory structure
OUTPUT_DIR = 'wikidata'

# Scraping configuration
SCRAPE_CONFIG = {
    # Whether to convert HTML to PDF (requires weasyprint or pdfkit+wkhtmltopdf)
    'convert_to_pdf': False,

    # Delay between requests (seconds)
    'download_delay': 1,

    # Maximum number of pages to scrape per wiki (0 = unlimited)
    'max_pages_per_wiki': 0,

    # User agent string
    'user_agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',

    # Number of pages to scrape before updating the URL tracking file
    'update_frequency': 10,

    # Hours to wait before re-scraping the same URL
    'rescrape_delay_hours': 24,
}

# Scrapy settings
SCRAPY_SETTINGS = {
    'BOT_NAME': 'wiki_scraper',
    'ROBOTSTXT_OBEY': False,
    'DOWNLOAD_DELAY': SCRAPE_CONFIG['download_delay'],
    'RANDOMIZE_DOWNLOAD_DELAY': 0.5,
    'CONCURRENT_REQUESTS': 16,
    'CONCURRENT_REQUESTS_PER_DOMAIN': 8,
    'USER_AGENT': SCRAPE_CONFIG['user_agent'],
    'DEFAULT_REQUEST_HEADERS': {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en',
    },
}

def get_wiki_name_from_url(url: str) -> str:
    """Extract wiki name from URL"""
    # Extract from pattern: /display/WIKI_NAME/
    parts = url.split('/display/')
    if len(parts) > 1:
        return parts[1].split('/')[0]
    return 'unknown'

def get_output_dir(wiki_name: str) -> str:
    """Get output directory for a specific wiki"""
    return os.path.join(OUTPUT_DIR, wiki_name)

def get_html_dir(wiki_name: str) -> str:
    """Get HTML output directory for a specific wiki"""
    return os.path.join(get_output_dir(wiki_name), 'html')

def get_pdf_dir(wiki_name: str) -> str:
    """Get PDF output directory for a specific wiki"""
    return os.path.join(get_output_dir(wiki_name), 'pdf')

def get_url_tracking_file(wiki_name: str) -> str:
    """Get URL tracking file path for a specific wiki"""
    return os.path.join(get_output_dir(wiki_name), 'wikiURL.json')