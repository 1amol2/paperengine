from pydantic import BaseModel, Field


class TextBlock(BaseModel):
    """A cleaned text block with its source coordinates."""

    block_number: int = Field(ge=0)

    bbox: tuple[float, float, float, float]

    text: str = Field(min_length=1)

    word_count: int = Field(ge=0)


class CleanedPage(BaseModel):
    """A layout-aware representation of a PDF page."""

    page_number: int = Field(ge=1)

    width: float = Field(gt=0)

    height: float = Field(gt=0)

    blocks: list[TextBlock]

    text: str

    word_count: int = Field(ge=0)

    removed_rotated_lines: int = Field(default=0, ge=0)


class CleanedDocument(BaseModel):
    """A cleaned scientific document."""

    paper_id: str = Field(min_length=1)

    page_count: int = Field(ge=1)

    total_words: int = Field(ge=0)

    pages: list[CleanedPage]

    extraction_method: str = "pymupdf-layout"
