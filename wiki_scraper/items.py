"""
Scrapy items for wiki scraper
"""
import scrapy


class WikiPageItem(scrapy.Item):
    """Item representing a wiki page"""
    url = scrapy.Field()
    title = scrapy.Field()
    content = scrapy.Field()
    wiki_name = scrapy.Field()
    scraped_at = scrapy.Field()
    file_path = scrapy.Field()