from pathlib import Path

import pymupdf

from paperengine.exceptions import ExtractionError
from paperengine.extraction.text_cleaner import TextCleaner
from paperengine.models import (
    CleanedDocument,
    CleanedPage,
    TextBlock,
)


class LayoutExtractor:
    """Extract and normalize layout-aware PDF content."""

    def extract(
        self,
        paper_id: str,
        pdf_path: Path,
    ) -> CleanedDocument:

        if not pdf_path.is_file():
            raise ExtractionError(f"PDF file not found: {pdf_path}")

        pages: list[CleanedPage] = []

        try:
            with pymupdf.open(str(pdf_path)) as document:
                if not document.is_pdf:
                    raise ExtractionError("The supplied document is not a PDF.")

                if document.needs_pass:
                    raise ExtractionError("Password-protected PDFs are not supported.")

                if document.page_count == 0:
                    raise ExtractionError("The PDF contains no pages.")

                for page in document:
                    pages.append(self._extract_page(page))

        except (
            pymupdf.FileDataError,
            pymupdf.EmptyFileError,
            RuntimeError,
            OSError,
        ) as exc:
            raise ExtractionError(f"Failed to process PDF: {pdf_path}") from exc

        return CleanedDocument(
            paper_id=paper_id,
            page_count=len(pages),
            total_words=sum(page.word_count for page in pages),
            pages=pages,
        )

    def _extract_page(
        self,
        page: pymupdf.Page,
    ) -> CleanedPage:

        page_data = page.get_text(
            "dict",
            flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES,
            sort=True,
        )

        blocks: list[TextBlock] = []
        removed_rotated_lines = 0

        for block in page_data["blocks"]:
            if block["type"] != 0:
                continue

            lines: list[str] = []

            for line in block["lines"]:
                if not self._is_horizontal(line["dir"]):
                    removed_rotated_lines += 1
                    continue

                line_text = "".join(span["text"] for span in line["spans"])

                lines.append(line_text)

            text = TextCleaner.clean("\n".join(lines))

            if not text:
                continue

            blocks.append(
                TextBlock(
                    block_number=block["number"],
                    bbox=tuple(block["bbox"]),
                    text=text,
                    word_count=len(text.split()),
                )
            )

        page_text = "\n\n".join(block.text for block in blocks)

        return CleanedPage(
            page_number=page.number + 1,
            width=page.rect.width,
            height=page.rect.height,
            blocks=blocks,
            text=page_text,
            word_count=len(page_text.split()),
            removed_rotated_lines=removed_rotated_lines,
        )

    @staticmethod
    def _is_horizontal(
        direction: tuple[float, float],
    ) -> bool:

        x, y = direction

        return x >= 0.99 and abs(y) <= 0.01
