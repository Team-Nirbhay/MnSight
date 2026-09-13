import pytest
from fastapi.testclient import TestClient
from api.main import app
from src.models import DataSource

client = TestClient(app)

def test_get_mines_list():
    response = client.get("/mines")
    
    # If the database is not available for end-to-end tests
    if response.status_code == 503:
        pytest.skip("Database is not available for integration tests.")
        
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    if len(data) > 0:
        assert "id" in data[0]
        assert "name" in data[0]

def test_get_mine_by_id_success():
    response = client.get("/mines/SIM-MINE-A")
    if response.status_code == 503:
        pytest.skip("Database is not available for integration tests.")
    assert response.status_code == 200
    assert response.json()["id"] == "SIM-MINE-A"

def test_get_mine_by_id_not_found():
    response = client.get("/mines/INVALID-MINE-ID")
    if response.status_code == 503:
        pytest.skip("Database is not available for integration tests.")
    assert response.status_code == 404
    assert "not found in database" in response.json()["detail"].lower()

def test_get_recommendations_for_mine_success():
    response = client.get("/recommendations/SIM-MINE-A")
    if response.status_code == 503:
        pytest.skip("Database is not available for integration tests.")
    assert response.status_code == 200
    data = response.json()
    assert "engine_status" in data

def test_get_recommendations_for_mine_not_found():
    response = client.get("/recommendations/INVALID-MINE-ID")
    if response.status_code == 503:
        pytest.skip("Database is not available for integration tests.")
    assert response.status_code == 404
    assert "not found in database" in response.json()["detail"].lower()
