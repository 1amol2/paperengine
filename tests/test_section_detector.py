import pytest

from paperengine.models import (
    CleanedDocument,
    CleanedPage,
    SectionType,
    TextBlock,
)
from paperengine.processing import SectionDetector


@pytest.fixture
def sample_document():

    texts = [
        "A Research Paper",
        "Abstract",
        "This paper proposes a new architecture.",
        "1 Introduction",
        "Existing models have several limitations.",
        "2 Methodology",
        "We use attention mechanisms.",
        "2.1 Model Design",
        "The model contains multiple layers.",
        "3 Results",
        "The model improves accuracy.",
        "References",
        "Reference one.",
    ]

    blocks = [
        TextBlock(
            block_number=index,
            bbox=(72, 72, 500, 100),
            text=text,
            word_count=len(text.split()),
        )
        for index, text in enumerate(texts)
    ]

    page = CleanedPage(
        page_number=1,
        width=595,
        height=842,
        blocks=blocks,
        text="\n\n".join(texts),
        word_count=sum(block.word_count for block in blocks),
    )

    return CleanedDocument(
        paper_id="1706.03762v7",
        page_count=1,
        total_words=page.word_count,
        pages=[page],
    )


def test_detect_sections(sample_document):

    result = SectionDetector().detect(sample_document)

    assert result.section_count == 7


def test_detect_abstract(sample_document):

    result = SectionDetector().detect(sample_document)

    abstract = next(
        section
        for section in result.sections
        if section.section_type == SectionType.ABSTRACT
    )

    assert abstract.heading == "Abstract"

    assert abstract.text == ("This paper proposes a new architecture.")


def test_numbered_heading(sample_document):

    result = SectionDetector().detect(sample_document)

    introduction = next(
        section
        for section in result.sections
        if section.section_type == SectionType.INTRODUCTION
    )

    assert introduction.heading == "1 Introduction"
    assert introduction.level == 1


def test_subsection_level(sample_document):

    result = SectionDetector().detect(sample_document)

    subsection = next(
        section for section in result.sections if section.heading == "2.1 Model Design"
    )

    assert subsection.level == 2


def test_source_tracking(sample_document):

    result = SectionDetector().detect(sample_document)

    for section in result.sections:
        assert section.source_blocks

        for source in section.source_blocks:
            assert source.page_number == 1


def test_unique_section_ids(sample_document):

    result = SectionDetector().detect(sample_document)

    ids = [section.section_id for section in result.sections]

    assert len(ids) == len(set(ids))


def test_front_matter(sample_document):

    result = SectionDetector().detect(sample_document)

    assert result.sections[0].section_type == SectionType.FRONT_MATTER

    assert result.sections[0].text == "A Research Paper"


def test_references(sample_document):

    result = SectionDetector().detect(sample_document)

    assert result.sections[-1].section_type == SectionType.REFERENCES


def test_deterministic_output(sample_document):

    detector = SectionDetector()

    first = detector.detect(sample_document)
    second = detector.detect(sample_document)

    assert first == second


@pytest.mark.parametrize(
    ("lines", "expected"),
    [
        (
            ["1", "Introduction"],
            ("1 Introduction", 2),
        ),
        (
            ["3", "Model Architecture"],
            ("3 Model Architecture", 2),
        ),
        (
            ["3.2.1", "Scaled Dot-Product Attention"],
            ("3.2.1 Scaled Dot-Product Attention", 2),
        ),
        (
            ["1 Introduction"],
            ("1 Introduction", 1),
        ),
        (
            ["Abstract"],
            ("Abstract", 1),
        ),
        (
            ["2"],
            None,
        ),
        (
            ["This is a normal paragraph."],
            None,
        ),
    ],
)
def test_resolve_heading(lines, expected):
    detector = SectionDetector()

    assert detector._resolve_heading(lines) == expected


def test_detect_multiline_headings(sample_document):

    replacements = {
        "1 Introduction": "1\nIntroduction",
        "2 Methodology": "2\nMethodology",
        "2.1 Model Design": "2.1\nModel Design",
        "3 Results": "3\nResults",
    }

    for page in sample_document.pages:
        for block in page.blocks:
            block.text = replacements.get(
                block.text,
                block.text,
            )

    result = SectionDetector().detect(sample_document)

    assert result.section_count == 7

    introduction = next(
        section
        for section in result.sections
        if section.section_type == SectionType.INTRODUCTION
    )

    assert introduction.heading == "1 Introduction"

    assert introduction.text == ("Existing models have several limitations.")


def test_subsection_inherits_parent_type(sample_document):
    result = SectionDetector().detect(sample_document)

    subsection = next(
        section for section in result.sections if section.heading == "2.1 Model Design"
    )

    assert subsection.section_type == SectionType.METHODOLOGY


def test_top_level_does_not_inherit(sample_document):
    for page in sample_document.pages:
        for block in page.blocks:
            if block.text == "3 Results":
                block.text = "3 Additional Analysis"

    result = SectionDetector().detect(sample_document)

    section = next(
        section
        for section in result.sections
        if section.heading == "3 Additional Analysis"
    )

    assert section.section_type == SectionType.OTHER
