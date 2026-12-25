import httpx
import pytest

from paperengine.exceptions import DownloadError
from paperengine.ingestion import PDFDownloader

PDF_DATA = b"%PDF-1.7\nExample PDF data"


def test_download_pdf(sample_paper, tmp_path):
    def handler(request):
        return httpx.Response(200, content=PDF_DATA)

    transport = httpx.MockTransport(handler)
    destination = tmp_path / "paper.pdf"

    with httpx.Client(transport=transport) as client:
        downloader = PDFDownloader(client)

        result = downloader.download(
            sample_paper,
            destination,
        )

    assert result == destination
    assert destination.read_bytes() == PDF_DATA


def test_cached_pdf(sample_paper, tmp_path):
    destination = tmp_path / "paper.pdf"
    destination.write_bytes(PDF_DATA)

    def handler(request):
        pytest.fail("Cached PDF should not be downloaded again.")

    transport = httpx.MockTransport(handler)

    with httpx.Client(transport=transport) as client:
        downloader = PDFDownloader(client)

        result = downloader.download(
            sample_paper,
            destination,
        )

    assert result == destination


def test_invalid_pdf(sample_paper, tmp_path):
    def handler(request):
        return httpx.Response(
            200,
            content=b"<html>Error page</html>",
        )

    transport = httpx.MockTransport(handler)
    destination = tmp_path / "paper.pdf"

    with httpx.Client(transport=transport) as client:
        downloader = PDFDownloader(client)

        with pytest.raises(DownloadError):
            downloader.download(
                sample_paper,
                destination,
            )

    assert not destination.exists()
    assert list(tmp_path.iterdir()) == []


def test_download_failure(sample_paper, tmp_path):
    def handler(request):
        return httpx.Response(503)

    transport = httpx.MockTransport(handler)

    with httpx.Client(transport=transport) as client:
        downloader = PDFDownloader(client)

        with pytest.raises(DownloadError):
            downloader.download(
                sample_paper,
                tmp_path / "paper.pdf",
            )


def test_download_size_limit(
    sample_paper,
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(
        "paperengine.ingestion.downloader.MAX_DOWNLOAD_SIZE",
        10,
    )

    def handler(request):
        return httpx.Response(200, content=PDF_DATA)

    transport = httpx.MockTransport(handler)
    destination = tmp_path / "paper.pdf"

    with httpx.Client(transport=transport) as client:
        downloader = PDFDownloader(client)

        with pytest.raises(DownloadError):
            downloader.download(
                sample_paper,
                destination,
            )

    assert not destination.exists()
