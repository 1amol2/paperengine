import argparse
import sys

import httpx

from paperengine import __version__
from paperengine.exceptions import PaperEngineError
from paperengine.extraction import (
    LayoutExtractor,
    PDFExtractor,
)
from paperengine.ingestion import ArxivClient, PDFDownloader
from paperengine.processing import SectionDetector
from paperengine.storage import PaperStorage


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="paperengine",
        description="Convert research papers into educational videos.",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"paperengine {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command")

    fetch_parser = subparsers.add_parser(
        "fetch",
        help="Fetch research paper metadata from arXiv.",
    )

    fetch_parser.add_argument(
        "paper_id",
        help="arXiv paper identifier.",
    )

    fetch_parser.add_argument(
        "--json",
        action="store_true",
        help="Print metadata as JSON.",
    )

    fetch_parser.add_argument(
        "--download",
        action="store_true",
        help="Download the PDF and save metadata locally.",
    )

    fetch_parser.add_argument(
        "--force",
        action="store_true",
        help="Download again even if the PDF is cached.",
    )

    extract_parser = subparsers.add_parser(
        "extract",
        help="Extract text from a downloaded PDF.",
    )

    extract_parser.add_argument(
        "paper_id",
        help="Locally stored arXiv paper identifier.",
    )

    extract_parser.add_argument(
        "--json",
        action="store_true",
        help="Print extracted content as JSON.",
    )
    clean_parser = subparsers.add_parser(
        "clean",
        help="Extract and clean layout-aware PDF content.",
    )

    clean_parser.add_argument(
        "paper_id",
        help="Locally stored arXiv paper identifier.",
    )

    clean_parser.add_argument(
        "--json",
        action="store_true",
        help="Print cleaned document as JSON.",
    )
    sections_parser = subparsers.add_parser(
        "sections",
        help="Detect logical sections in a research paper.",
    )

    sections_parser.add_argument(
        "paper_id",
        help="Locally stored arXiv paper identifier.",
    )

    sections_parser.add_argument(
        "--json",
        action="store_true",
        help="Print detected sections as JSON.",
    )
    args = parser.parse_args()

    if args.command == "fetch":
        if args.force and not args.download:
            parser.error("--force requires --download")

        fetch_paper(
            args.paper_id,
            args.json,
            args.download,
            args.force,
        )

    elif args.command == "extract":
        extract_paper(
            args.paper_id,
            args.json,
        )
    elif args.command == "clean":
        clean_paper(
            args.paper_id,
            args.json,
        )
    elif args.command == "sections":
        detect_sections(
            args.paper_id,
            args.json,
        )
    else:
        parser.print_help()


def fetch_paper(
    paper_id: str,
    json_output: bool,
    download: bool = False,
    force: bool = False,
) -> None:
    try:
        with httpx.Client(
            timeout=30.0,
            follow_redirects=True,
            headers={"User-Agent": f"PaperEngine/{__version__}"},
        ) as http_client:
            arxiv_client = ArxivClient(http_client)
            paper = arxiv_client.fetch(paper_id)

            if download:
                storage = PaperStorage()
                downloader = PDFDownloader(http_client)

                pdf_path = downloader.download(
                    paper,
                    storage.pdf_path(paper.id),
                    force=force,
                )

                metadata_path = storage.save_metadata(paper)

                print(
                    f"PDF available at: {pdf_path}",
                    file=sys.stderr,
                )

                print(
                    f"Metadata saved to: {metadata_path}",
                    file=sys.stderr,
                )

        if json_output:
            print(paper.model_dump_json(indent=2))

        else:
            print(f"ID: {paper.id}")
            print(f"Title: {paper.title}")
            print(f"Authors: {', '.join(paper.authors)}")
            print(f"Published: {paper.published_at.date()}")
            print(f"Categories: {', '.join(paper.categories)}")
            print(f"PDF: {paper.pdf_url}")

    except PaperEngineError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


def extract_paper(
    paper_id: str,
    json_output: bool = False,
) -> None:
    try:
        storage = PaperStorage()
        extractor = PDFExtractor()

        pdf_path = storage.pdf_path(paper_id)

        document = extractor.extract(
            paper_id,
            pdf_path,
        )

        output_path = storage.save_extracted(document)

        print(
            f"Extracted content saved to: {output_path}",
            file=sys.stderr,
        )

        if json_output:
            print(document.model_dump_json(indent=2))

        else:
            print(f"Paper ID: {document.paper_id}")
            print(f"Pages: {document.page_count}")
            print(f"Total words: {document.total_words}")
            print(f"Extraction method: {document.extraction_method}")

            if document.total_words == 0:
                print(
                    "Warning: No extractable text found. The document may require OCR.",
                    file=sys.stderr,
                )

    except PaperEngineError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


def clean_paper(
    paper_id: str,
    json_output: bool = False,
) -> None:

    try:
        storage = PaperStorage()
        extractor = LayoutExtractor()

        document = extractor.extract(
            paper_id,
            storage.pdf_path(paper_id),
        )

        output_path = storage.save_cleaned(document)

        print(
            f"Cleaned content saved to: {output_path}",
            file=sys.stderr,
        )

        if json_output:
            print(document.model_dump_json(indent=2))

        else:
            removed_lines = sum(page.removed_rotated_lines for page in document.pages)

            total_blocks = sum(len(page.blocks) for page in document.pages)

            print(f"Paper ID: {document.paper_id}")
            print(f"Pages: {document.page_count}")
            print(f"Total words: {document.total_words}")
            print(f"Text blocks: {total_blocks}")
            print(f"Removed rotated lines: {removed_lines}")
            print(f"Extraction method: {document.extraction_method}")

    except PaperEngineError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


def detect_sections(
    paper_id: str,
    json_output: bool = False,
) -> None:

    try:
        storage = PaperStorage()

        cleaned_document = storage.load_cleaned(paper_id)

        detector = SectionDetector()

        document = detector.detect(cleaned_document)

        output_path = storage.save_sections(document)

        print(
            f"Sections saved to: {output_path}",
            file=sys.stderr,
        )

        if json_output:
            print(document.model_dump_json(indent=2))

        else:
            print(f"Paper ID: {document.paper_id}")
            print(f"Sections: {document.section_count}")
            print()

            for section in document.sections:
                indent = "  " * (section.level - 1)

                print(
                    f"{indent}{section.heading} "
                    f"[{section.section_type.value}] "
                    f"({section.word_count} words)"
                )

    except PaperEngineError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
