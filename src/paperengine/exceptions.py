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
