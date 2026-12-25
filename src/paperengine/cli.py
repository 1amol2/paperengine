import argparse
import sys

import httpx

from paperengine import __version__
from paperengine.exceptions import PaperEngineError
from paperengine.ingestion import ArxivClient


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="paperengine",
        description=("An automated research-to-video generation engine."),
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(
        dest="command",
    )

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
        help="Display metadata as JSON.",
    )

    args = parser.parse_args()

    if args.command == "fetch":
        fetch_paper(args.paper_id, args.json)

    else:
        parser.print_help()


def fetch_paper(
    paper_id: str,
    json_output: bool,
) -> None:

    try:
        with httpx.Client(
            timeout=30.0,
            follow_redirects=True,
            headers={"User-Agent": f"PaperEngine/{__version__}"},
        ) as http_client:
            client = ArxivClient(http_client)

            paper = client.fetch(paper_id)

        if json_output:
            print(paper.model_dump_json(indent=2))
            return

        print(f"ID: {paper.id}")
        print(f"Title: {paper.title}")
        print(f"Authors: {', '.join(paper.authors)}")
        print(f"Published: {paper.published_at.date()}")
        print(f"Categories: {', '.join(paper.categories)}")
        print(f"PDF: {paper.pdf_url}")

    except PaperEngineError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
