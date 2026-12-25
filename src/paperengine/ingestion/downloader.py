import os
import tempfile
from pathlib import Path

import httpx

from paperengine.exceptions import DownloadError
from paperengine.models import Paper

MAX_DOWNLOAD_SIZE = 100 * 1024 * 1024
CHUNK_SIZE = 64 * 1024


class PDFDownloader:
    def __init__(self, client: httpx.Client):
        self._client = client

    def download(
        self,
        paper: Paper,
        destination: Path,
        force: bool = False,
    ) -> Path:
        url = httpx.URL(str(paper.pdf_url))

        if url.scheme != "https" or url.host != "arxiv.org":
            raise DownloadError("Only HTTPS downloads from arxiv.org are allowed.")

        temporary_path = None

        try:
            if not force and self._is_pdf(destination):
                return destination

            destination.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            with self._client.stream(
                "GET",
                url,
                follow_redirects=False,
            ) as response:
                response.raise_for_status()

                downloaded_bytes = 0

                with tempfile.NamedTemporaryFile(
                    mode="wb",
                    dir=destination.parent,
                    delete=False,
                ) as file:
                    temporary_path = Path(file.name)

                    for chunk in response.iter_bytes(chunk_size=CHUNK_SIZE):
                        downloaded_bytes += len(chunk)

                        if downloaded_bytes > MAX_DOWNLOAD_SIZE:
                            raise DownloadError("PDF exceeds the 100 MiB size limit.")

                        file.write(chunk)

            if not self._is_pdf(temporary_path):
                raise DownloadError("Downloaded file is not a valid PDF candidate.")

            os.replace(temporary_path, destination)

            return destination

        except (httpx.HTTPError, OSError) as exc:
            raise DownloadError(f"Failed to download paper: {paper.id}") from exc

        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    @staticmethod
    def _is_pdf(path: Path) -> bool:
        if not path.is_file():
            return False

        with path.open("rb") as file:
            return file.read(5) == b"%PDF-"
