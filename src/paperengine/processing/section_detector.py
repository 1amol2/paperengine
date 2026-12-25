import re

from paperengine.models.cleaned_document import CleanedDocument
from paperengine.models.section import (
    Section,
    SectionedDocument,
    SectionType,
    SourceBlock,
)

NUMBERED_HEADING = re.compile(
    r"^(?P<number>\d+(?:\.\d+)*)\.?\s+"
    r"(?P<title>[A-Z].*)$"
)
SECTION_NUMBER = re.compile(r"^\d+(?:\.\d+)*\.?$")

SECTION_ALIASES = {
    SectionType.ABSTRACT: ("abstract",),
    SectionType.INTRODUCTION: ("introduction",),
    SectionType.BACKGROUND: (
        "background",
        "related work",
        "literature review",
    ),
    SectionType.METHODOLOGY: (
        "method",
        "methods",
        "methodology",
        "model architecture",
        "materials and methods",
        "proposed approach",
        "training",
        "experimental setup",
    ),
    SectionType.RESULTS: (
        "results",
        "evaluation",
        "experimental results",
        "experiments",
    ),
    SectionType.DISCUSSION: ("discussion",),
    SectionType.CONCLUSION: (
        "conclusion",
        "conclusions",
        "future work",
    ),
    SectionType.LIMITATIONS: ("limitations",),
    SectionType.REFERENCES: (
        "references",
        "bibliography",
    ),
    SectionType.ACKNOWLEDGMENTS: (
        "acknowledgments",
        "acknowledgements",
    ),
    SectionType.APPENDIX: (
        "appendix",
        "appendices",
        "supplementary material",
    ),
}


class SectionDetector:
    """Detect logical sections using deterministic heuristics."""

    def detect(
        self,
        document: CleanedDocument,
    ) -> SectionedDocument:

        sections: list[Section] = []
        section_stack: list[tuple[int, SectionType]] = []
        current_heading = "Front Matter"
        current_type = SectionType.FRONT_MATTER
        current_level = 1

        current_text: list[str] = []
        current_sources: list[SourceBlock] = []

        def flush_section() -> None:
            if not current_text and not current_sources:
                return

            text = "\n\n".join(current_text)

            sections.append(
                Section(
                    section_id=(f"{document.paper_id}:section-{len(sections) + 1:04d}"),
                    heading=current_heading,
                    section_type=current_type,
                    level=current_level,
                    text=text,
                    word_count=len(text.split()),
                    source_blocks=current_sources.copy(),
                )
            )

        for page in document.pages:
            for block in page.blocks:
                source = SourceBlock(
                    page_number=page.page_number,
                    block_number=block.block_number,
                    bbox=block.bbox,
                )

                lines = block.text.splitlines()

                if not lines:
                    continue

                resolved = self._resolve_heading(lines)

                if resolved is not None:
                    heading_text, consumed_lines = resolved

                    parsed = self._parse_heading(heading_text)

                    assert parsed is not None

                    _, level, section_type = parsed

                    flush_section()

                    while section_stack and section_stack[-1][0] >= level:
                        section_stack.pop()

                    if section_type == SectionType.OTHER and section_stack:
                        section_type = section_stack[-1][1]

                    section_stack.append((level, section_type))

                    current_heading = heading_text
                    current_type = section_type
                    current_level = level

                    current_text = []
                    current_sources = [source]

                    remaining_text = "\n".join(lines[consumed_lines:]).strip()

                    if remaining_text:
                        current_text.append(remaining_text)

                else:
                    current_text.append(block.text)
                    current_sources.append(source)

        flush_section()

        return SectionedDocument(
            paper_id=document.paper_id,
            section_count=len(sections),
            sections=sections,
        )

    def _resolve_heading(
        self,
        lines: list[str],
    ) -> tuple[str, int] | None:

        if not lines:
            return None

        first_line = lines[0].strip()

        # Case 1: Number and title on separate lines.
        if len(lines) >= 2 and SECTION_NUMBER.fullmatch(first_line):
            candidate = f"{first_line} {lines[1].strip()}"

            if self._parse_heading(candidate) is not None:
                return candidate, 2

        # Case 2: Complete heading on the first line.
        if self._parse_heading(first_line) is not None:
            return first_line, 1

        return None

    def _parse_heading(
        self,
        text: str,
    ) -> tuple[str, int, SectionType] | None:

        text = text.strip()

        if not text:
            return None

        if len(text.split()) > 15:
            return None

        if text.endswith((".", "?", "!", ";")):
            return None

        match = NUMBERED_HEADING.fullmatch(text)

        if match:
            number = match.group("number")
            title = match.group("title")

            level = number.count(".") + 1

            return (
                title,
                level,
                self._classify(title),
            )

        section_type = self._classify(text)

        if section_type != SectionType.OTHER:
            return text, 1, section_type

        return None

    @staticmethod
    def _classify(title: str) -> SectionType:

        normalized = title.strip().casefold()

        for section_type, aliases in SECTION_ALIASES.items():
            if normalized in aliases:
                return section_type

        return SectionType.OTHER
