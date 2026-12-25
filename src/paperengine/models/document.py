from pydantic import BaseModel, Field


class ExtractedPage(BaseModel):
    """Text extracted from an individual PDF page."""

    page_number: int = Field(ge=1)
    text: str
    word_count: int = Field(ge=0)


class ExtractedDocument(BaseModel):
    """Structured representation of an extracted PDF."""

    paper_id: str = Field(min_length=1)
    page_count: int = Field(ge=1)
    total_words: int = Field(ge=0)
    pages: list[ExtractedPage]
    extraction_method: str = "pymupdf"
