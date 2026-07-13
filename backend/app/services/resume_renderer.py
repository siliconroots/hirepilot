from pathlib import Path
from uuid import UUID

from weasyprint import HTML

from app.core.config import get_settings
from app.services.markdown_format import markdown_to_html


class ResumeRenderer:
    def markdown_to_pdf(self, markdown: str, job_id: UUID) -> str:
        settings = get_settings()
        output_dir = Path(settings.generated_assets_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = output_dir / f"resume_{job_id}.pdf"
        HTML(string=markdown_to_html(markdown)).write_pdf(str(pdf_path))
        return str(pdf_path)
