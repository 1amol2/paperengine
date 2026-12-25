import httpx
import pytest

from paperengine.exceptions import (
    ArxivAPIError,
    InvalidPaperIdError,
    PaperNotFoundError,
)
from paperengine.ingestion import ArxivClient

SAMPLE_XML = """
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:arxiv="http://arxiv.org/schemas/atom">

    <entry>
        <id>https://arxiv.org/abs/1706.03762v7</id>

        <title>Attention Is All You Need</title>

        <summary>Example research abstract.</summary>

        <published>2017-06-12T17:57:34Z</published>

        <updated>2023-08-02T00:41:18Z</updated>

        <author>
            <name>Ashish Vaswani</name>
        </author>

        <category term="cs.CL"/>

        <arxiv:primary_category term="cs.CL"/>

        <link title="pdf"
              href="https://arxiv.org/pdf/1706.03762v7"/>

    </entry>
</feed>
"""


def test_fetch_paper():
    def handler(request: httpx.Request):
        assert request.method == "GET"
        assert request.url.params["id_list"] == "1706.03762"

        return httpx.Response(200, text=SAMPLE_XML)

    transport = httpx.MockTransport(handler)

    with httpx.Client(transport=transport) as client:
        arxiv = ArxivClient(client)
        paper = arxiv.fetch("1706.03762")

    assert paper.id == "1706.03762v7"
    assert paper.title == "Attention Is All You Need"
    assert paper.authors == ["Ashish Vaswani"]
    assert paper.primary_category == "cs.CL"
    assert paper.categories == ["cs.CL"]


def test_invalid_paper_id():
    def handler(request):
        pytest.fail("Invalid IDs must not trigger HTTP requests.")

    transport = httpx.MockTransport(handler)

    with httpx.Client(transport=transport) as client:
        arxiv = ArxivClient(client)

        with pytest.raises(InvalidPaperIdError):
            arxiv.fetch("invalid-id")


def test_paper_not_found():
    def handler(request):
        return httpx.Response(
            200,
            text='<feed xmlns="http://www.w3.org/2005/Atom"/>',
        )

    transport = httpx.MockTransport(handler)

    with httpx.Client(transport=transport) as client:
        arxiv = ArxivClient(client)

        with pytest.raises(PaperNotFoundError):
            arxiv.fetch("1706.03762")


def test_api_failure():
    def handler(request):
        return httpx.Response(503)

    transport = httpx.MockTransport(handler)

    with httpx.Client(transport=transport) as client:
        arxiv = ArxivClient(client)

        with pytest.raises(ArxivAPIError):
            arxiv.fetch("1706.03762")


def test_invalid_xml():
    def handler(request):
        return httpx.Response(200, text="<invalid")

    transport = httpx.MockTransport(handler)

    with httpx.Client(transport=transport) as client:
        arxiv = ArxivClient(client)

        with pytest.raises(ArxivAPIError):
            arxiv.fetch("1706.03762")
