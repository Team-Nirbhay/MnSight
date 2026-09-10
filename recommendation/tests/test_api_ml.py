import pytest
from fastapi.testclient import TestClient
from api.main import app
from src.models import DataSource

client = TestClient(app)

def test_get_forecast_simulated():
    response = client.get("/forecast/SIM-MINE-A")
    if response.status_code == 503:
        pytest.skip("Database is not available for integration tests.")
    assert response.status_code == 200
    data = response.json()
    assert "predicted_tonnage" in data
    assert "model_name" in data
    assert data["model_name"] is None
    # Ensure simulated data source is preserved
    assert data["data_source"] == DataSource.SIMULATED.value

def test_get_risk_simulated():
    response = client.get("/risk/SIM-MINE-A")
    if response.status_code == 503:
        pytest.skip("Database is not available for integration tests.")
    assert response.status_code == 200
    data = response.json()
    assert "risk_level" in data
    assert "expected_shortfall" in data
    assert "model_name" in data
    assert data["model_name"] is None
    assert data["data_source"] == DataSource.SIMULATED.value

def test_get_prospectivity_unavailable():
    response = client.get("/prospectivity")
    assert response.status_code == 200
    data = response.json()
    assert data["available"] is False
    assert "not yet implemented" in data["message"]
    assert data.get("model_name") is None
    assert data.get("data_source") is None

