"""
Document Service.
Read and summarize PDF, Word, Excel, PowerPoint files.
"""
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class DocumentService:
    """Parse and summarize various document formats."""

    async def read(self, file_path: str) -> str:
        """Auto-detect format and extract text."""
        path = Path(file_path)
        ext = path.suffix.lower()

        extractors = {
            ".pdf":  self._read_pdf,
            ".docx": self._read_docx,
            ".xlsx": self._read_xlsx,
            ".xls":  self._read_xlsx,
            ".pptx": self._read_pptx,
            ".txt":  self._read_txt,
        }

        extractor = extractors.get(ext)
        if not extractor:
            raise ValueError(f"Unsupported file format: {ext}")
        return await extractor(file_path)

    async def _read_pdf(self, path: str) -> str:
        import pdfplumber
        text = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text.append(page.extract_text() or "")
        return "\n".join(text)

    async def _read_docx(self, path: str) -> str:
        from docx import Document
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)

    async def _read_xlsx(self, path: str) -> str:
        import openpyxl
        wb = openpyxl.load_workbook(path, data_only=True)
        lines = []
        for sheet in wb.worksheets:
            lines.append(f"=== Sheet: {sheet.title} ===")
            for row in sheet.iter_rows(values_only=True):
                lines.append("\t".join(str(c) if c is not None else "" for c in row))
        return "\n".join(lines)

    async def _read_pptx(self, path: str) -> str:
        from pptx import Presentation
        prs = Presentation(path)
        lines = []
        for i, slide in enumerate(prs.slides, 1):
            lines.append(f"=== Slide {i} ===")
            for shape in slide.shapes:
                if shape.has_text_frame:
                    lines.append(shape.text_frame.text)
        return "\n".join(lines)

    async def _read_txt(self, path: str) -> str:
        return Path(path).read_text(encoding="utf-8")

    async def summarize(self, file_path: str, max_length: int = 500) -> str:
        """Read and summarize a document."""
        from core.ai_router import ai_router, TaskType
        content = await self.read(file_path)
        truncated = content[:12000]  # Stay within context window
        summary = await ai_router.route(
            prompt=f"Summarize this document concisely (max {max_length} words):\n\n{truncated}",
            task_type=TaskType.DOCUMENT_ANALYSIS,
        )
        return summary


document_service = DocumentService()
