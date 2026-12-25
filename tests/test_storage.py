import json

import pytest

from paperengine.exceptions import StorageError
from paperengine.storage import PaperStorage


def test_save_metadata(sample_paper, tmp_path):
    storage = PaperStorage(root=tmp_path)

    path = storage.save_metadata(sample_paper)

    assert path.exists()

    data = json.loads(path.read_text(encoding="utf-8"))

    assert data["id"] == sample_paper.id
    assert data["title"] == sample_paper.title


def test_pdf_path(tmp_path):
    storage = PaperStorage(root=tmp_path)

    path = storage.pdf_path("1706.03762v7")

    assert path == (tmp_path / "1706.03762v7" / "paper.pdf")


def test_legacy_paper_id(tmp_path):
    storage = PaperStorage(root=tmp_path)

    path = storage.paper_directory("hep-th/9901001")

    assert path == tmp_path / "hep-th_9901001"


def test_invalid_storage_id(tmp_path):
    storage = PaperStorage(root=tmp_path)

    with pytest.raises(StorageError):
        storage.paper_directory("../../invalid")


def test_save_extracted(tmp_path):
    from paperengine.models import (
        ExtractedDocument,
        ExtractedPage,
    )

    storage = PaperStorage(root=tmp_path)

    document = ExtractedDocument(
        paper_id="1706.03762v7",
        page_count=1,
        total_words=2,
        pages=[
            ExtractedPage(
                page_number=1,
                text="Hello science",
                word_count=2,
            )
        ],
    )

    path = storage.save_extracted(document)

    assert path == storage.extracted_path(document.paper_id)

    restored = ExtractedDocument.model_validate_json(path.read_text(encoding="utf-8"))

    assert restored == document


def test_save_cleaned(tmp_path):
    from paperengine.models import (
        CleanedDocument,
        CleanedPage,
    )

    storage = PaperStorage(root=tmp_path)

    document = CleanedDocument(
        paper_id="1706.03762v7",
        page_count=1,
        total_words=0,
        pages=[
            CleanedPage(
                page_number=1,
                width=595,
                height=842,
                blocks=[],
                text="",
                word_count=0,
            )
        ],
    )

    path = storage.save_cleaned(document)

    assert path == storage.cleaned_path(document.paper_id)

    restored = CleanedDocument.model_validate_json(path.read_text(encoding="utf-8"))

    assert restored == document
