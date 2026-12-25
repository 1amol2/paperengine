import os
import tempfile
from pathlib import Path

from pydantic import BaseModel, ValidationError

from paperengine.exceptions import StorageError
from paperengine.ingestion.arxiv_client import ARXIV_ID_PATTERN
from paperengine.models import (
    CleanedDocument,
    ExtractedDocument,
    Paper,
    SectionedDocument,
)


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

    def extracted_path(self, paper_id: str) -> Path:
        return self.paper_directory(paper_id) / "extracted.json"

    def save_metadata(self, paper: Paper) -> Path:
        return self._write_json(
            self.metadata_path(paper.id),
            paper,
        )

    def save_extracted(
        self,
        document: ExtractedDocument,
    ) -> Path:
        return self._write_json(
            self.extracted_path(document.paper_id),
            document,
        )

    @staticmethod
    def _write_json(
        path: Path,
        model: BaseModel,
    ) -> Path:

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

                file.write(model.model_dump_json(indent=2))

            os.replace(temporary_path, path)

            return path

        except OSError as exc:
            raise StorageError(f"Failed to save JSON: {path}") from exc

        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def cleaned_path(self, paper_id: str) -> Path:
        return self.paper_directory(paper_id) / "cleaned.json"

    def save_cleaned(
        self,
        document: CleanedDocument,
    ) -> Path:
        return self._write_json(
            self.cleaned_path(document.paper_id),
            document,
        )

    def sections_path(self, paper_id: str) -> Path:
        return self.paper_directory(paper_id) / "sections.json"

    def load_cleaned(
        self,
        paper_id: str,
    ) -> CleanedDocument:

        path = self.cleaned_path(paper_id)

        try:
            return CleanedDocument.model_validate_json(path.read_text(encoding="utf-8"))

        except (OSError, ValidationError) as exc:
            raise StorageError(f"Failed to load cleaned document: {path}") from exc

    def save_sections(
        self,
        document: SectionedDocument,
    ) -> Path:

        return self._write_json(
            self.sections_path(document.paper_id),
            document,
        )
