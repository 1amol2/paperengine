from pathlib import Path

import pymupdf

from paperengine.exceptions import ExtractionError
from paperengine.models import ExtractedDocument, ExtractedPage


class PDFExtractor:
    """Extract structured text from PDF documents."""

    def extract(
        self,
        paper_id: str,
        pdf_path: Path,
    ) -> ExtractedDocument:

        if not pdf_path.is_file():
            raise ExtractionError(f"PDF file not found: {pdf_path}")

        pages: list[ExtractedPage] = []

        try:
            with pymupdf.open(str(pdf_path)) as document:
                if not document.is_pdf:
                    raise ExtractionError("The supplied document is not a PDF.")

                if document.needs_pass:
                    raise ExtractionError("Password-protected PDFs are not supported.")

                if document.page_count == 0:
                    raise ExtractionError("The PDF contains no pages.")

                for page in document:
                    text = page.get_text(
                        "text",
                        sort=True,
                    ).strip()

                    extracted_page = ExtractedPage(
                        page_number=page.number + 1,
                        text=text,
                        word_count=len(text.split()),
                    )

                    pages.append(extracted_page)

        except (
            pymupdf.FileDataError,
            pymupdf.EmptyFileError,
            RuntimeError,
            OSError,
        ) as exc:
            raise ExtractionError(f"Failed to extract PDF: {pdf_path}") from exc

        return ExtractedDocument(
            paper_id=paper_id,
            page_count=len(pages),
            total_words=sum(page.word_count for page in pages),
            pages=pages,
        )
