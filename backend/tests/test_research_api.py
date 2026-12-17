from app.connectors.registry import ConnectorRegistry
from app.connectors.wikidata import WikidataConnector


def test_research_api_and_history_use_selected_connector(client) -> None:
    registry = ConnectorRegistry()
    registry.register(WikidataConnector())

    from app.connectors.registry import get_registry
    from app.main import app

    app.dependency_overrides[get_registry] = lambda: registry

    from app.connectors.results import CompanyResearchResult

    connector = registry.get("wikidata")
    connector.research = lambda query: CompanyResearchResult(
        provider="wikidata",
        source_url="https://www.wikidata.org/wiki/Q42",
        company_data={"name": query.name, "domain": "acme.example"},
        raw_fields={"wikidata_id": "Q42"},
        match_status="exact_name",
        match_reason="Single exact label match",
    )

    response = client.post("/api/v1/research", json={"name": "Acme"})
    history = client.get("/api/v1/research/jobs")

    assert response.status_code == 200
    assert response.json()["data"]["job"]["status"] == "succeeded"
    assert response.json()["data"]["company"]["domain"] == "acme.example"
    assert history.json()["data"]["total"] == 1
