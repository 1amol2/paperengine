import pymupdf
import pytest

from paperengine.exceptions import ExtractionError
from paperengine.extraction import LayoutExtractor


@pytest.fixture
def layout_pdf(tmp_path):
    path = tmp_path / "layout.pdf"

    with pymupdf.open() as document:
        page = document.new_page()

        page.insert_text(
            (72, 72),
            "Attention Is All You Need",
        )

        page.insert_text(
            (72, 120),
            "Transformers use attention mechanisms.",
        )

        page.insert_text(
            (25, 400),
            "arXiv:1706.03762v7",
            rotate=90,
        )

        document.save(str(path))

    return path


def test_extract_layout(layout_pdf):
    result = LayoutExtractor().extract(
        "1706.03762v7",
        layout_pdf,
    )

    assert result.page_count == 1
    assert result.total_words == 9
    assert result.extraction_method == "pymupdf-layout"


def test_remove_rotated_text(layout_pdf):
    result = LayoutExtractor().extract(
        "1706.03762v7",
        layout_pdf,
    )

    page = result.pages[0]

    assert "arXiv:" not in page.text
    assert page.removed_rotated_lines == 1


def test_preserve_horizontal_text(layout_pdf):
    result = LayoutExtractor().extract(
        "1706.03762v7",
        layout_pdf,
    )

    assert "Attention Is All You Need" in result.pages[0].text

    assert "Transformers use attention mechanisms." in result.pages[0].text


def test_block_coordinates(layout_pdf):
    result = LayoutExtractor().extract(
        "1706.03762v7",
        layout_pdf,
    )

    for block in result.pages[0].blocks:
        x0, y0, x1, y1 = block.bbox

        assert x0 < x1
        assert y0 < y1


def test_missing_pdf(tmp_path):
    with pytest.raises(ExtractionError):
        LayoutExtractor().extract(
            "1706.03762v7",
            tmp_path / "missing.pdf",
        )


def test_invalid_pdf(tmp_path):
    path = tmp_path / "invalid.pdf"
    path.write_bytes(b"This is not a PDF.")

    with pytest.raises(ExtractionError):
        LayoutExtractor().extract(
            "1706.03762v7",
            path,
        )


def test_blank_page(tmp_path):
    path = tmp_path / "blank.pdf"

    with pymupdf.open() as document:
        document.new_page()
        document.save(str(path))

    result = LayoutExtractor().extract(
        "1706.03762v7",
        path,
    )

    assert result.page_count == 1
    assert result.total_words == 0
    assert result.pages[0].blocks == []
