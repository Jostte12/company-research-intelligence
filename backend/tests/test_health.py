from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_real_service_and_database_status() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "data": {
            "service": "Company Research Intelligence",
            "version": "0.1.0",
            "status": "ok",
            "database": "available",
        },
        "error": None,
    }


def test_unknown_route_uses_consistent_error_envelope() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    payload = response.json()
    assert payload["data"] is None
    assert payload["error"]["code"] == "not_found"
    assert payload["error"]["message"]
