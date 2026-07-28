import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.main import create_app


def test_dashboard_endpoint_returns_dataset() -> None:
    client = TestClient(create_app())

    response = client.get("/api/dashboard")

    assert response.status_code == 200
    assert response.json()["metadata"]["architecture_version"] == "1.3.0"


def test_dashboard_health_endpoint_returns_factory_status() -> None:
    client = TestClient(create_app())

    response = client.get("/api/dashboard/health")

    assert response.status_code == 200
    assert response.json()["factory_health"] == 84.96
    assert response.json()["factory_status"] == "Healthy"


def test_all_api_001_endpoints_are_registered() -> None:
    client = TestClient(create_app())
    endpoints = [
        "/api/dashboard",
        "/api/dashboard/health",
        "/api/dashboard/risks",
        "/api/dashboard/opportunities",
        "/api/kpi",
        "/api/buildings",
        "/api/departments",
        "/api/equipment",
        "/api/electrical",
        "/api/air",
        "/api/water",
        "/api/space",
        "/api/capex",
        "/api/lifecycle",
    ]

    for endpoint in endpoints:
        response = client.get(endpoint)
        assert response.status_code == 200, endpoint


def test_swagger_openapi_is_available() -> None:
    client = TestClient(create_app())

    response = client.get("/api/openapi.json")

    assert response.status_code == 200
    assert "/api/dashboard" in response.json()["paths"]
