# Wiki Scraper

A Scrapy-based wiki scraper designed for Confluence wikis with authentication and intelligent duplicate prevention.

## Features

- **Multi-wiki support**: Configure multiple wiki entry points
- **Cookie-based authentication**: Uses cookies from `cookie.json`
- **Intelligent URL tracking**: Prevents duplicate scraping within 24 hours
- **Directory structure**: Organized output with HTML and optional PDF formats
- **Rate limiting**: Configurable delays between requests
- **Incremental updates**: Records scraping progress every 10 pages

## Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Optional PDF support** (install one):
   ```bash
   # Option 1: WeasyPrint (recommended)
   pip install weasyprint

   # Option 2: pdfkit (requires wkhtmltopdf installed separately)
   pip install pdfkit
   ```

3. **Configure wikis**: Edit `config.py` to add your wiki entry points
   ```python
   WIKI_ENTRIES = {
       'LIGAL': 'https://wiki.dentsplysirona.com/display/LIGAL/Architecture+Lightning+Home',
       'KNOW': 'https://wiki.dentsplysirona.com/display/KNOW/Knowledge+Home',
   }
   ```

4. **Setup authentication**: Create `cookie.json` with your authentication cookies
   ```json
   [
       {
           "name": "cookie_name",
           "value": "cookie_value",
           "domain": ".dentsplysirona.com"
       }
   ]
   ```

## Usage

### Basic Usage

```bash
# Scrape all configured wikis
python main.py

# Scrape a specific wiki
python main.py --wiki LIGAL

# Scrape with PDF conversion
python main.py --pdf

# Limit pages per wiki
python main.py --max-pages 100

# Custom delay between requests
python main.py --delay 2.0

# Show statistics
python main.py --stats
```

### Advanced Configuration

Edit `config.py` to customize:

- `convert_to_pdf`: Enable PDF conversion by default
- `download_delay`: Delay between requests
- `max_pages_per_wiki`: Limit pages per wiki
- `update_frequency`: How often to update tracking files
- `rescrape_delay_hours`: Hours to wait before re-scraping URLs

## Output Structure

```
wikidata/
├── LIGAL/
│   ├── html/           # HTML files
│   ├── pdf/            # PDF files (if enabled)
│   └── wikiURL.json    # URL tracking data
└── KNOW/
    ├── html/
    ├── pdf/
    └── wikiURL.json
```

## URL Tracking

The scraper maintains a `wikiURL.json` file for each wiki containing:

```json
{
  "wiki_name": "LIGAL",
  "last_updated": "2023-10-01T12:00:00",
  "total_urls": 150,
  "scraped_urls": {
    "https://example.com/page1": "2023-10-01T12:00:00",
    "https://example.com/page2": "2023-10-01T11:30:00"
  }
}
```

## Command Line Options

- `--wiki {WIKI_NAME|all}`: Specify which wiki to scrape (default: all)
- `--max-pages N`: Maximum pages to scrape per wiki (0 = unlimited)
- `--delay N`: Delay between requests in seconds (default: 1.0)
- `--pdf`: Enable PDF conversion
- `--stats`: Show statistics about tracked URLs

## Examples

```bash
# Quick start - scrape all wikis with defaults
python main.py

# Scrape specific wiki with PDF output
python main.py --wiki LIGAL --pdf

# Conservative scraping with longer delays
python main.py --delay 3.0 --max-pages 50

# Check what's been scraped so far
python main.py --stats
```

## Notes

- URLs are automatically deduplicated based on path (query params and fragments removed)
- The scraper respects the 24-hour re-scrape delay by default
- Progress is saved every 10 pages to prevent data loss
- HTML content includes metadata about scraping time and source URL
- PDF conversion is optional and requires additional dependencies