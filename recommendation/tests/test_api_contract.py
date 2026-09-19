import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_get_contract_forecast_7_days():
    response = client.get("/api/forecast/M01?horizon_days=7")
    if response.status_code == 503:
        pytest.skip("Database is not available")
    assert response.status_code == 200
    data = response.json()
    assert data["mine_id"] == "M01"
    assert data["horizon_days"] == 7
    assert len(data["forecast"]) == 7
    assert data["model_version"] == "synthetic-fallback-v1"
    assert data["schema_version"] == "1.0"
    for point in data["forecast"]:
        assert "date" in point
        assert "predicted_production" in point

def test_get_contract_forecast_30_days():
    response = client.get("/api/forecast/M01?horizon_days=30")
    if response.status_code == 503:
        pytest.skip("Database is not available")
    assert response.status_code == 200
    data = response.json()
    assert data["horizon_days"] == 30
    assert len(data["forecast"]) == 30

def test_get_contract_forecast_90_days():
    response = client.get("/api/forecast/M01?horizon_days=90")
    if response.status_code == 503:
        pytest.skip("Database is not available")
    assert response.status_code == 200
    data = response.json()
    assert data["horizon_days"] == 90
    assert len(data["forecast"]) == 90

def test_get_contract_forecast_invalid_horizon():
    response = client.get("/api/forecast/M01?horizon_days=14")
    if response.status_code == 503:
        pytest.skip("Database is not available")
    assert response.status_code == 400
    assert "horizon_days must be 7, 30, or 90" in response.json()["detail"]

def test_get_contract_forecast_unknown_mine():
    response = client.get("/api/forecast/UNKNOWN-MINE?horizon_days=7")
    if response.status_code == 503:
        pytest.skip("Database is not available")
    assert response.status_code == 404

def test_get_contract_risk():
    response = client.get("/api/risk/M01")
    if response.status_code == 503:
        pytest.skip("Database is not available")
    assert response.status_code == 200
    data = response.json()
    assert data["mine_id"] == "M01"
    assert "target" in data
    assert "forecast" in data
    assert "shortfall" in data
    assert "status" in data
    assert "schema_version" in data

def test_cors_headers():
    response = client.options(
        "/api/forecast/M01?horizon_days=7",
        headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "GET"}
    )
    assert response.headers.get("access-control-allow-origin") == "http://localhost:3000"
