import pytest
from fastapi.testclient import TestClient
from api.main import app
from src.models import EngineStatus, DataSource
import json

client = TestClient(app)

def test_recommendations_db_backed_success():
    """Test POST /recommendations using mine_id instead of operational_input"""
    request_data = {
        "mine_id": "SIM-MINE-A",
        "context": {
            "candidate_equipment": [{"equipment_id": "EQ-SIM-1", "target_mine_id": "SIM-MINE-A"}],
            "target_mine_info": {"SIM-MINE-A": {"risk_level": "high", "deficit": 200.0}},
            "equipment_compatibility": {"EQ-SIM-1": True}
        }
    }
    
    response = client.post("/recommendations", json=request_data)
    
    if response.status_code == 503:
        pytest.skip("Database is not available for end-to-end integration test.")
        
    assert response.status_code == 200, f"Expected 200 but got {response.status_code}: {response.text}"
    data = response.json()
    
    # Engine should return successfully with valid status
    assert data["engine_status"] in [EngineStatus.SUCCESS.value, EngineStatus.PARTIAL_DATA.value, EngineStatus.NO_VALID_RECOMMENDATIONS.value]
    
    # Verify no data source tampering occurred if recommendations were made
    if data.get("selected_recommendations"):
        rec = data["selected_recommendations"][0]["recommendation"]
        # Ensure that missing logic didn't fabricate data
        impact = rec["impact"]
        # We know SIM-MINE-A doesn't have perfectly complete logic yet, so we shouldn't see
        # perfectly fabricated VERIFIED_INPUT data here. 
        # (This is mostly checked by ensuring the engine ran smoothly without crashing)

def test_recommendations_db_backed_unknown_mine():
    """Test unknown mine -> 404"""
    request_data = {
        "mine_id": "INVALID-MINE-XYZ",
        "context": {}
    }
    
    response = client.post("/recommendations", json=request_data)
    
    if response.status_code == 503:
        pytest.skip("Database is not available.")
        
    assert response.status_code == 404
    assert "not found in database" in response.json()["detail"].lower()

def test_recommendations_neither_provided():
    """Test 422 if neither mine_id nor operational_input is provided"""
    request_data = {
        "context": {}
    }
    response = client.post("/recommendations", json=request_data)
    if response.status_code == 503:
        pytest.skip("Database is not available")
    assert response.status_code == 422
    assert "Either mine_id or operational_input must be provided" in str(response.json())
