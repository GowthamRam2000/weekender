"""Document parser using Sarvam Vision with 10-page batching."""

import asyncio
from pathlib import Path
from typing import Any

import structlog

from src.config import get_settings
from src.utils.sarvam_client import SarvamClient

logger = structlog.get_logger()


class DocumentParser:
    """Parse PDF/DOCX documents using Sarvam Vision.

    Handles plain text files directly without API call.
    Handles documents >10 pages by splitting into batches.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.max_pages = self.settings.vision_max_pages_per_job

    async def parse(self, file_path: Path, language: str = "en-IN") -> dict[str, Any]:
        """Parse a document end-to-end.

        Returns dict with:
            - markdown: combined markdown text
            - structured_data: combined structured data
            - pages: list of page dicts
        """
        logger.info("document.parse.start", file=file_path.name, language=language)

        suffix = file_path.suffix.lower()

        # Handle plain text directly
        if suffix in (".txt", ".md", ".text"):
            text = await asyncio.to_thread(file_path.read_text, encoding="utf-8")
            logger.info("document.parse.text_direct", file=file_path.name, chars=len(text))
            return {
                "markdown": text,
                "structured_data": {"pages": [{"page_number": 1, "text": text}]},
                "pages": [{"page_number": 1, "text": text}],
                "job_id": "direct-text",
            }

        # Use Sarvam Vision for PDF/images
        client = SarvamClient()
        result = await client.parse_document(file_path, language=language, output_format="md")

        structured = result.get("structured_data", {})
        pages = structured.get("pages", []) if isinstance(structured, dict) else []

        logger.info(
            "document.parse.complete",
            file=file_path.name,
            pages=len(pages),
            job_id=result.get("job_id"),
        )

        return {
            "markdown": result.get("markdown", ""),
            "structured_data": structured,
            "pages": pages,
            "job_id": result.get("job_id"),
        }
