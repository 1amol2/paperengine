from datetime import UTC, datetime

import pytest

from paperengine.models import Paper


@pytest.fixture
def sample_paper() -> Paper:
    return Paper(
        id="1706.03762v7",
        title="Attention Is All You Need",
        authors=["Ashish Vaswani"],
        abstract="Example research abstract.",
        published_at=datetime(2017, 6, 12, tzinfo=UTC),
        categories=["cs.CL"],
        primary_category="cs.CL",
        source_url="https://arxiv.org/abs/1706.03762v7",
        pdf_url="https://arxiv.org/pdf/1706.03762v7",
    )
