"""
Scrapy pipelines for processing scraped items
"""
import os
import hashlib
from urllib.parse import urlparse, unquote

from config import get_html_dir, get_pdf_dir, SCRAPE_CONFIG
from wiki_scraper.utils.pdf_converter import PDFConverter


class WikiScrapingPipeline:
    """Pipeline for processing and saving wiki pages"""

    def __init__(self, settings=None):
        self.pdf_converter = None
        self.settings = settings

        # Check PDF conversion setting from Scrapy settings or config
        convert_to_pdf = False
        if settings and settings.get('convert_to_pdf', False):
            convert_to_pdf = True
        elif SCRAPE_CONFIG.get('convert_to_pdf', False):
            convert_to_pdf = True

        if convert_to_pdf:
            try:
                self.pdf_converter = PDFConverter()
                print(f"PDF converter initialized using method: {self.pdf_converter.get_method()}")
            except Exception as e:
                print(f"Failed to initialize PDF converter: {e}")
                self.pdf_converter = None

    @classmethod
    def from_crawler(cls, crawler):
        return cls(settings=crawler.settings)

    def process_item(self, item, spider):
        """Process scraped item and save to appropriate directory"""
        wiki_name = item['wiki_name']
        url = item['url']
        content = item['content']

        # Create directories
        html_dir = get_html_dir(wiki_name)
        os.makedirs(html_dir, exist_ok=True)

        if self.pdf_converter:
            pdf_dir = get_pdf_dir(wiki_name)
            os.makedirs(pdf_dir, exist_ok=True)

        # Generate filename from URL
        filename = self._generate_filename(url)

        # Save HTML content
        html_path = os.path.join(html_dir, f"{filename}.html")
        self._save_html(content, html_path, item)
        item['file_path'] = html_path

        # Convert to PDF if enabled
        if self.pdf_converter:
            pdf_path = os.path.join(get_pdf_dir(wiki_name), f"{filename}.pdf")
            try:
                self.pdf_converter.html_to_pdf(content, pdf_path, item.get('title', 'No Title'))
                spider.logger.info(f"Converted to PDF: {pdf_path}")
            except Exception as e:
                spider.logger.error(f"Failed to convert to PDF: {e}")

        spider.logger.info(f"Saved: {html_path}")
        return item

    def _generate_filename(self, url: str) -> str:
        """Generate a safe filename from URL"""
        # Parse URL to get path
        parsed = urlparse(url)
        path = unquote(parsed.path)

        # Remove common prefixes and clean up
        path = path.replace('/display/', '').replace('/pages/', '')

        # Replace invalid characters
        filename = path.replace('/', '_').replace('\\', '_').replace(':', '_')
        filename = filename.replace('?', '_').replace('*', '_').replace('<', '_')
        filename = filename.replace('>', '_').replace('|', '_').replace('"', '_')

        # Remove multiple underscores and trim
        while '__' in filename:
            filename = filename.replace('__', '_')

        filename = filename.strip('_')

        # If filename is empty or too long, use URL hash
        if not filename or len(filename) > 200:
            url_hash = hashlib.md5(url.encode('utf-8')).hexdigest()[:12]
            filename = f"page_{url_hash}"

        return filename

    def _save_html(self, content: str, file_path: str, item: dict):
        """Save HTML content to file with metadata"""
        try:
            # Create complete HTML document if content is just a fragment
            if not content.strip().lower().startswith('<!doctype') and not content.strip().lower().startswith('<html'):
                html_template = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{item.get('title', 'Wiki Page')}</title>
    <meta name="scraped-url" content="{item.get('url', '')}">
    <meta name="scraped-at" content="{item.get('scraped_at', '')}">
    <meta name="wiki-name" content="{item.get('wiki_name', '')}">
</head>
<body>
{content}
</body>
</html>"""
                content = html_template

            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

        except Exception as e:
            raise Exception(f"Failed to save HTML to {file_path}: {e}")