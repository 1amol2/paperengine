import re
import xml.etree.ElementTree as ET

import httpx
from pydantic import ValidationError

from paperengine.exceptions import (
    ArxivAPIError,
    InvalidPaperIdError,
    PaperNotFoundError,
)
from paperengine.models import Paper

ARXIV_API_URL = "https://export.arxiv.org/api/query"

NAMESPACES = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}

ARXIV_ID_PATTERN = re.compile(r"(?:\d{4}\.\d{4,5}|[a-zA-Z.-]+/\d{7})(?:v[1-9]\d*)?")


class ArxivClient:
    """Client for retrieving research papers from arXiv."""

    def __init__(self, client: httpx.Client):
        self._client = client

    def fetch(self, paper_id: str) -> Paper:
        """Fetch metadata for a single arXiv paper."""

        paper_id = paper_id.strip()

        if not ARXIV_ID_PATTERN.fullmatch(paper_id):
            raise InvalidPaperIdError(f"Invalid arXiv paper ID: {paper_id}")

        try:
            response = self._client.get(
                ARXIV_API_URL,
                params={"id_list": paper_id},
            )

            response.raise_for_status()

        except httpx.HTTPError as exc:
            raise ArxivAPIError(f"Failed to retrieve paper: {paper_id}") from exc

        return self._parse_response(
            response.text,
            paper_id,
        )

    def _parse_response(
        self,
        xml_data: str,
        paper_id: str,
    ) -> Paper:
        """Convert an Atom XML response into a Paper."""

        try:
            root = ET.fromstring(xml_data)

        except ET.ParseError as exc:
            raise ArxivAPIError("Received invalid XML from arXiv.") from exc

        entry = root.find("atom:entry", NAMESPACES)

        if entry is None:
            raise PaperNotFoundError(f"Paper not found: {paper_id}")

        source_url = self._get_text(entry, "atom:id")

        if not source_url.startswith(
            (
                "https://arxiv.org/abs/",
                "http://arxiv.org/abs/",
            )
        ):
            raise ArxivAPIError("arXiv returned an unexpected entry.")

        resolved_id = source_url.split("/abs/", 1)[1]

        authors = [
            self._get_text(author, "atom:name")
            for author in entry.findall("atom:author", NAMESPACES)
        ]

        categories = [
            category.get("term", "")
            for category in entry.findall("atom:category", NAMESPACES)
            if category.get("term")
        ]

        primary_category = entry.find(
            "arxiv:primary_category",
            NAMESPACES,
        )

        pdf_link = entry.find(
            "atom:link[@title='pdf']",
            NAMESPACES,
        )

        pdf_url = pdf_link.get("href") if pdf_link is not None else None

        if not pdf_url:
            pdf_url = f"https://arxiv.org/pdf/{resolved_id}"

        try:
            return Paper(
                id=resolved_id,
                title=self._get_text(entry, "atom:title"),
                authors=authors,
                abstract=self._get_text(entry, "atom:summary"),
                published_at=self._get_text(entry, "atom:published"),
                updated_at=self._get_text(entry, "atom:updated") or None,
                categories=categories,
                primary_category=(
                    primary_category.get("term")
                    if primary_category is not None
                    else None
                ),
                source_url=source_url,
                pdf_url=pdf_url,
                source="arxiv",
            )

        except ValidationError as exc:
            raise ArxivAPIError("arXiv returned invalid paper metadata.") from exc

    @staticmethod
    def _get_text(
        element: ET.Element,
        path: str,
    ) -> str:
        """Extract and normalize XML text."""

        value = element.findtext(
            path,
            default="",
            namespaces=NAMESPACES,
        )

        return " ".join(value.split())
