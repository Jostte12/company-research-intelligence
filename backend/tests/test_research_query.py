import pytest
from pydantic import ValidationError

from app.schemas.research import ResearchQuery


def test_research_query_requires_a_name_or_domain() -> None:
    with pytest.raises(ValidationError):
        ResearchQuery()


def test_research_query_defaults_to_wikidata() -> None:
    query = ResearchQuery(name="Acme")

    assert query.sources == ["wikidata"]
