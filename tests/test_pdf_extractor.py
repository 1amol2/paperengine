import pymupdf
import pytest

from paperengine.exceptions import ExtractionError
from paperengine.extraction import PDFExtractor


@pytest.fixture
def sample_pdf(tmp_path):
    path = tmp_path / "sample.pdf"

    with pymupdf.open() as document:
        first_page = document.new_page()

        first_page.insert_text(
            (72, 72),
            "Attention is all you need.",
        )

        second_page = document.new_page()

        second_page.insert_text(
            (72, 72),
            "Transformers use attention mechanisms.",
        )

        document.save(str(path))

    return path


def test_extract_pdf(sample_pdf):
    extractor = PDFExtractor()

    result = extractor.extract(
        "1706.03762v7",
        sample_pdf,
    )

    assert result.paper_id == "1706.03762v7"
    assert result.page_count == 2
    assert result.total_words == 9
    assert result.extraction_method == "pymupdf"


def test_page_numbering(sample_pdf):
    extractor = PDFExtractor()

    result = extractor.extract(
        "1706.03762v7",
        sample_pdf,
    )

    assert result.pages[0].page_number == 1
    assert result.pages[1].page_number == 2


def test_extracted_text(sample_pdf):
    extractor = PDFExtractor()

    result = extractor.extract(
        "1706.03762v7",
        sample_pdf,
    )

    assert result.pages[0].text == "Attention is all you need."

    assert result.pages[1].text == "Transformers use attention mechanisms."


def test_missing_pdf(tmp_path):
    extractor = PDFExtractor()

    with pytest.raises(ExtractionError):
        extractor.extract(
            "1706.03762v7",
            tmp_path / "missing.pdf",
        )


def test_invalid_pdf(tmp_path):
    path = tmp_path / "invalid.pdf"
    path.write_bytes(b"This is not a PDF.")

    extractor = PDFExtractor()

    with pytest.raises(ExtractionError):
        extractor.extract(
            "1706.03762v7",
            path,
        )


def test_blank_page(tmp_path):
    path = tmp_path / "blank.pdf"

    with pymupdf.open() as document:
        document.new_page()
        document.save(str(path))

    extractor = PDFExtractor()

    result = extractor.extract(
        "1706.03762v7",
        path,
    )

    assert result.page_count == 1
    assert result.total_words == 0
    assert result.pages[0].text == ""
