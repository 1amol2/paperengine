class PaperEngineError(Exception):
    """Base exception for PaperEngine."""


class IngestionError(PaperEngineError):
    """Raised when research paper ingestion fails."""


class InvalidPaperIdError(IngestionError):
    """Raised when a paper identifier is invalid."""


class PaperNotFoundError(IngestionError):
    """Raised when a research paper cannot be found."""


class ArxivAPIError(IngestionError):
    """Raised when the arXiv API request or response fails."""


class DownloadError(IngestionError):
    """Raised when a paper PDF cannot be downloaded."""


class StorageError(PaperEngineError):
    """Raised when local paper storage fails."""


class ExtractionError(PaperEngineError):
    """Raised when document extraction fails."""
