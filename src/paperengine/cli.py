import argparse
import sys

import httpx

from paperengine import __version__
from paperengine.exceptions import PaperEngineError
from paperengine.ingestion import ArxivClient, PDFDownloader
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
