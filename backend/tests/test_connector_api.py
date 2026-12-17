def test_connector_api_returns_real_descriptors(client) -> None:
    response = client.get("/api/v1/connectors")

    assert response.status_code == 200
    payload = response.json()["data"]
    providers = {connector["provider"] for connector in payload}
    assert {"wikidata", "linkedin", "trustpilot", "google_places"}.issubset(providers)
    assert all(connector["status"] for connector in payload)
    assert all(connector["access_method"] for connector in payload)
