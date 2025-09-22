"""
Scrapy settings for wiki_scraper project
"""

BOT_NAME = 'wiki_scraper'

SPIDER_MODULES = ['wiki_scraper.spiders']
NEWSPIDER_MODULE = 'wiki_scraper.spiders'

# Obey robots.txt rules
ROBOTSTXT_OBEY = False

# Configure maximum concurrent requests performed by Scrapy (default: 16)
CONCURRENT_REQUESTS = 16

# Configure a delay for requests for the same website (default: 0)
DOWNLOAD_DELAY = 1
RANDOMIZE_DOWNLOAD_DELAY = 0.5

# The download delay setting will honor only one of:
CONCURRENT_REQUESTS_PER_DOMAIN = 8

# Disable cookies (enabled by default)
COOKIES_ENABLED = True

# Enable and configure the AutoThrottle extension (disabled by default)
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 60
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
AUTOTHROTTLE_DEBUG = False

# Configure pipelines
ITEM_PIPELINES = {
    'wiki_scraper.pipelines.WikiScrapingPipeline': 300,
}

# User agent
USER_AGENT = 'wiki_scraper (+http://www.yourdomain.com)'

# Configure default request headers
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en',
}

# Enable autothrottling
AUTOTHROTTLE_ENABLED = True