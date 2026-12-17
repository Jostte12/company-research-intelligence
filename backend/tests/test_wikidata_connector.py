import httpx
import pytest
import respx

from app.connectors.wikidata import WikidataConnector
from app.core.errors import APIProblem
from app.schemas.research import ResearchQuery

SEARCH_PAYLOAD = {
    "search": [
        {
            "id": "Q42",
            "label": "Acme",
            "description": "technology company",
            "aliases": ["Acme Analytics"],
        }
    ]
}

ENTITY_PAYLOAD = {
    "entities": {
        "Q42": {
            "id": "Q42",
            "labels": {"en": {"value": "Acme"}},
            "descriptions": {"en": {"value": "Acme is a research company"}},
            "claims": {
                "P856": [
                    {"mainsnak": {"datavalue": {"value": "https://www.acme.example"}}}
                ],
                "P571": [
                    {"mainsnak": {"datavalue": {"value": "+2001-01-01T00:00:00Z"}}}
                ],
                "P1128": [{"mainsnak": {"datavalue": {"value": "250"}}}],
                "P17": [{"mainsnak": {"datavalue": {"value": {"id": "Q1"}}}}],
                "P159": [{"mainsnak": {"datavalue": {"value": {"id": "Q2"}}}}],
                "P452": [{"mainsnak": {"datavalue": {"value": {"id": "Q3"}}}}],
                "P968": [{"mainsnak": {"datavalue": {"value": "hello@acme.example"}}}],
                "P1329": [{"mainsnak": {"datavalue": {"value": "+1 555 0100"}}}],
            },
        }
    }
}

LABELS_PAYLOAD = {
    "entities": {
        "Q1": {"labels": {"en": {"value": "Exampleland"}}},
        "Q2": {"labels": {"en": {"value": "Example City"}}},
        "Q3": {"labels": {"en": {"value": "Market research"}}},
    }
}


def wikidata_handler(request: httpx.Request) -> httpx.Response:
    action = request.url.params.get("action")
    if action == "wbsearchentities":
        return httpx.Response(200, json=SEARCH_PAYLOAD)
    if action == "wbgetentities":
        return httpx.Response(200, json=LABELS_PAYLOAD)
    return httpx.Response(400, json={"error": "unexpected action"})


@respx.mock
def test_wikidata_connector_extracts_real_api_shapes_with_attribution() -> None:
    respx.get("https://www.wikidata.org/w/api.php").mock(side_effect=wikidata_handler)
    respx.get("https://www.wikidata.org/wiki/Special:EntityData/Q42.json").mock(
        return_value=httpx.Response(200, json=ENTITY_PAYLOAD)
    )
    connector = WikidataConnector()

    result = connector.research(ResearchQuery(name="Acme", domain="acme.example"))

    assert result.match_status == "exact_domain"
    assert result.company_data["domain"] == "acme.example"
    assert result.company_data["founded_year"] == 2001
    assert result.company_data["employee_count"] == 250
    assert result.company_data["country"] == "Exampleland"
    assert result.company_data["city"] == "Example City"
    assert result.company_data["industry"] == "Market research"
    assert result.company_data["public_email"] == "hello@acme.example"
    assert result.source_url == "https://www.wikidata.org/wiki/Q42"
    assert result.raw_fields["wikidata_id"] == "Q42"


@respx.mock
def test_wikidata_retries_rate_limit_with_bounded_retry() -> None:
    search = respx.get("https://www.wikidata.org/w/api.php").mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "0"}),
            httpx.Response(200, json=SEARCH_PAYLOAD),
            httpx.Response(200, json=LABELS_PAYLOAD),
        ]
    )
    respx.get("https://www.wikidata.org/wiki/Special:EntityData/Q42.json").mock(
        return_value=httpx.Response(200, json=ENTITY_PAYLOAD)
    )
    connector = WikidataConnector(max_retries=1)

    result = connector.research(ResearchQuery(name="Acme", domain="acme.example"))

    assert result.company_data["name"] == "Acme"
    assert search.call_count == 3
    assert search.calls[0].response.status_code == 429
    assert search.calls[1].response.status_code == 200


@respx.mock
def test_wikidata_rejects_ambiguous_name_only_matches() -> None:
    respx.get("https://www.wikidata.org/w/api.php").mock(
        return_value=httpx.Response(
            200,
            json={
                "search": [
                    {"id": "Q10", "label": "Acme", "description": "one company"},
                    {"id": "Q11", "label": "Acme", "description": "another company"},
                ]
            },
        )
    )
    connector = WikidataConnector()

    with pytest.raises(APIProblem) as error:
        connector.research(ResearchQuery(name="Acme"))

    assert error.value.status_code == 409
    assert error.value.code == "ambiguous_company_match"
    assert len(error.value.details["candidates"]) == 2


@pytest.mark.live
def test_live_wikidata_microsoft_research() -> None:
    connector = WikidataConnector(max_retries=2)

    result = connector.research(ResearchQuery(name="Microsoft", domain="microsoft.com"))

    assert result.company_data["domain"] == "microsoft.com"
    assert result.source_url.startswith("https://www.wikidata.org/wiki/Q")
