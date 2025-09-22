"""
PDF conversion utility for converting HTML content to PDF
"""
import os
import tempfile
from typing import Optional

try:
    import weasyprint
    WEASYPRINT_AVAILABLE = True
except (ImportError, OSError, Exception):
    WEASYPRINT_AVAILABLE = False

try:
    import pdfkit
    PDFKIT_AVAILABLE = True
except ImportError:
    PDFKIT_AVAILABLE = False


class PDFConverter:
    """Converts HTML content to PDF using available libraries"""

    def __init__(self):
        self.method = self._detect_conversion_method()
        if not self.method:
            raise Exception(
                "No PDF conversion library available.\n"
                "Options:\n"
                "1. For weasyprint: Install system dependencies first\n"
                "   - macOS: brew install pango gdk-pixbuf libffi\n"
                "   - Then: pip install weasyprint\n"
                "2. For pdfkit: Install wkhtmltopdf (currently discontinued in brew)\n"
                "   - Download from: https://wkhtmltopdf.org/downloads.html\n"
                "   - Then: pip install pdfkit\n"
                "3. Alternative: Use HTML-only mode (omit --pdf flag)"
            )

    def _detect_conversion_method(self) -> Optional[str]:
        """Detect which PDF conversion method is available"""
        if WEASYPRINT_AVAILABLE:
            return 'weasyprint'
        elif PDFKIT_AVAILABLE:
            return 'pdfkit'
        else:
            return None

    def html_to_pdf(self, html_content: str, output_path: str, title: str = "Wiki Page"):
        """
        Convert HTML content to PDF

        Args:
            html_content: HTML content to convert
            output_path: Path to save the PDF file
            title: Title for the PDF document
        """
        if self.method == 'weasyprint':
            self._convert_with_weasyprint(html_content, output_path, title)
        elif self.method == 'pdfkit':
            self._convert_with_pdfkit(html_content, output_path, title)
        else:
            raise Exception("No PDF conversion method available")

    def _convert_with_weasyprint(self, html_content: str, output_path: str, title: str):
        """Convert using WeasyPrint"""
        try:
            # Ensure HTML is complete document
            if not html_content.strip().lower().startswith('<!doctype'):
                html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1, h2, h3 {{ color: #333; }}
        img {{ max-width: 100%; height: auto; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; }}
    </style>
</head>
<body>
{html_content}
</body>
</html>"""

            # Create PDF
            html_doc = weasyprint.HTML(string=html_content)
            html_doc.write_pdf(output_path)

        except Exception as e:
            raise Exception(f"WeasyPrint conversion failed: {e}")

    def _convert_with_pdfkit(self, html_content: str, output_path: str, title: str):
        """Convert using pdfkit (wkhtmltopdf)"""
        try:
            # Check if wkhtmltopdf is available
            import subprocess
            try:
                subprocess.run(['which', 'wkhtmltopdf'], check=True, capture_output=True)
            except subprocess.CalledProcessError:
                raise Exception("wkhtmltopdf binary not found. Install with: brew install wkhtmltopdf")

            # Ensure HTML is complete document
            if not html_content.strip().lower().startswith('<!doctype'):
                html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1, h2, h3 {{ color: #333; }}
        img {{ max-width: 100%; height: auto; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; }}
    </style>
</head>
<body>
{html_content}
</body>
</html>"""

            # Configure options
            options = {
                'page-size': 'A4',
                'margin-top': '0.75in',
                'margin-right': '0.75in',
                'margin-bottom': '0.75in',
                'margin-left': '0.75in',
                'encoding': "UTF-8",
                'no-outline': None,
                'enable-local-file-access': None
            }

            # Create PDF
            pdfkit.from_string(html_content, output_path, options=options)

        except Exception as e:
            raise Exception(f"pdfkit conversion failed: {e}. Install dependencies with: brew install wkhtmltopdf")

    def is_available(self) -> bool:
        """Check if PDF conversion is available"""
        return self.method is not None

    def get_method(self) -> str:
        """Get the current conversion method"""
        return self.method or "None"