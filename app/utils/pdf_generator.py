import os
import uuid
from datetime import datetime

from app.core.logger import logger


class PDFGenerator:
    """
    Generates PDF files from HTML content using WeasyPrint.
    """
    def html_to_pdf(self, html_content: str, output_path: str) -> str:
        """
        Convert HTML string to a PDF file.
        Args:
            html_content: The full HTML document string.
            output_path: File path where the PDF will be saved.
        Returns:
            The output_path on success.
        """
        try:
            from weasyprint import HTML

            os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
            HTML(string=html_content).write_pdf(output_path)
            logger.info("PDF generated: %s", output_path)
            return output_path

        except Exception as e:
            logger.exception("PDF generation failed: %s", e)
            raise

    @staticmethod
    def generate_filename(prefix: str = "report") -> str:
        """
        Generate a unique PDF filename.
        Args:
            prefix: A descriptive prefix for the file.
        Returns:
            A filename string like 'prefix_20260706_abc123.pdf'
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        short_id = uuid.uuid4().hex[:6]
        safe_prefix = prefix.replace(" ", "_").replace("/", "_")
        return f"{safe_prefix}_{timestamp}_{short_id}.pdf"
