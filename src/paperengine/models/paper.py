from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class Paper(BaseModel):
    """Metadata representing a scientific research paper."""

    id: str = Field(min_length=1)

    title: str = Field(min_length=1)

    authors: list[str] = Field(min_length=1)

    abstract: str = Field(min_length=1)

    published_at: datetime

    updated_at: datetime | None = None

    categories: list[str] = Field(default_factory=list)

    primary_category: str | None = None

    source_url: HttpUrl

    pdf_url: HttpUrl

    source: str = "arxiv"
