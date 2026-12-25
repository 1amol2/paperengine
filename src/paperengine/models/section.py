from enum import StrEnum

from pydantic import BaseModel, Field


class SectionType(StrEnum):
    FRONT_MATTER = "front_matter"
    ABSTRACT = "abstract"
    INTRODUCTION = "introduction"
    BACKGROUND = "background"
    METHODOLOGY = "methodology"
    RESULTS = "results"
    DISCUSSION = "discussion"
    CONCLUSION = "conclusion"
    LIMITATIONS = "limitations"
    REFERENCES = "references"
    ACKNOWLEDGMENTS = "acknowledgments"
    APPENDIX = "appendix"
    OTHER = "other"


class SourceBlock(BaseModel):
    """Location of content within the original PDF."""

    page_number: int = Field(ge=1)
    block_number: int = Field(ge=0)
    bbox: tuple[float, float, float, float]


class Section(BaseModel):
    """A logical section of a research paper."""

    section_id: str
    heading: str
    section_type: SectionType
    level: int = Field(ge=1)
    text: str
    word_count: int = Field(ge=0)
    source_blocks: list[SourceBlock]


class SectionedDocument(BaseModel):
    """Research paper organized into logical sections."""

    paper_id: str
    section_count: int = Field(ge=0)
    sections: list[Section]

    detection_method: str = "heuristic-v1"
