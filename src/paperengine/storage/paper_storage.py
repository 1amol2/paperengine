import os
import tempfile
from pathlib import Path

from paperengine.exceptions import StorageError
from paperengine.ingestion.arxiv_client import ARXIV_ID_PATTERN
from paperengine.models import Paper


class PaperStorage:
    def __init__(
        self,
        root: Path = Path("data/papers"),
    ):
        self.root = root

    def paper_directory(self, paper_id: str) -> Path:
        if not ARXIV_ID_PATTERN.fullmatch(paper_id):
            raise StorageError("Invalid paper identifier.")

        safe_id = paper_id.replace("/", "_")

        return self.root / safe_id

    def pdf_path(self, paper_id: str) -> Path:
        return self.paper_directory(paper_id) / "paper.pdf"

    def metadata_path(self, paper_id: str) -> Path:
        return self.paper_directory(paper_id) / "metadata.json"

    def save_metadata(self, paper: Paper) -> Path:
        path = self.metadata_path(paper.id)
        temporary_path = None

        try:
            path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=path.parent,
                delete=False,
            ) as file:
                temporary_path = Path(file.name)

                file.write(paper.model_dump_json(indent=2))

            os.replace(temporary_path, path)

            return path

        except OSError as exc:
            raise StorageError(f"Failed to save metadata: {paper.id}") from exc

        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)
