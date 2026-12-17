def test_company_api_filters_and_preserves_source_urls(client) -> None:
    response = client.post(
        "/api/v1/companies",
        json={"name": "Acme", "website": "https://www.acme.example", "country": "France"},
    )
    assert response.status_code == 201
    company = response.json()["data"]

    listed = client.get("/api/v1/companies?domain=acme.example&country=France")
    detail = client.get(f"/api/v1/companies/{company['id']}")

    assert listed.status_code == 200
    assert listed.json()["data"]["total"] == 1
    assert listed.json()["data"]["items"][0]["domain"] == "acme.example"
    assert detail.json()["data"]["website"] == "https://www.acme.example"
