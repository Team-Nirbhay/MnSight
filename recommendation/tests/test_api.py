import pytest
from fastapi.testclient import TestClient
from api.main import app
from src.models import EngineStatus
from tests.test_engine import get_base_input
import json
from api.database.config import get_db

@pytest.fixture(autouse=True, scope="module")
def mock_db_dependency():
    def override_get_db():
        yield None
    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()


client = TestClient(app)

@pytest.mark.parametrize("url", ["/health", "/api/health"])
def test_health_check(url):
    """Test 1: GET /health -> 200"""
    response = client.get(url)
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_recommendations_invalid_request():
    """Test 5: Invalid request -> 422"""
    response = client.post("/recommendations", json={"bad_field": "data"})
    assert response.status_code == 422

def test_recommendations_real_engine_call():
    """
    Test 2 & 6 & 8: Verify the API invokes run_engine() and returns 200 with PARTIAL_DATA.
    Uses actual simulated input, avoiding mocking the whole engine.
    Also verifies no fabricated impact values are secretly returned.
    """
    # Use real base input and dictionary unpacking to simulate JSON request
    op_in_dict = json.loads(get_base_input().model_dump_json())
    
    # Clearly labelled SIMULATED data for context
    context = {
        "candidate_equipment": [{"equipment_id": "EQ-1", "target_mine_id": "SIM-MINE"}],
        "target_mine_info": {"SIM-MINE": {"risk_level": "high", "deficit": 200.0}},
        "equipment_compatibility": {"EQ-1": True}
    }
    
    request_data = {
        "operational_input": op_in_dict,
        "context": context
    }
    
    response = client.post("/recommendations", json=request_data)
    assert response.status_code == 200
    
    data = response.json()
    # The actual engine returns PARTIAL_DATA for this context in the tests
    assert data["engine_status"] == EngineStatus.PARTIAL_DATA.value
    
    # 7 & 8: Verify JSON serialization and that impact values are structurally correct
    assert "selected_recommendations" in data
    assert "unoptimizable_recommendations" in data
    assert len(data["unoptimizable_recommendations"]) == 1
    
    rec = data["unoptimizable_recommendations"][0]["recommendation"]
    impact = rec["impact"]
    # Ensure it's not fabricating production gain
    assert impact["estimated_production_increase"]["value"] is None
    assert impact["estimated_production_increase"]["available"] is False

def test_recommendations_success_status(monkeypatch):
    """Test 1 & 7: SUCCESS -> 200, checks JSON serialization"""
    op_in_dict = json.loads(get_base_input().model_dump_json())
    
    def mock_run_engine(*args, **kwargs):
        from src.models import EngineResponse
        from datetime import datetime, timezone
        return EngineResponse(
            response_id="TEST-RESP-1",
            timestamp=datetime.now(timezone.utc),
            engine_status=EngineStatus.SUCCESS,
            selected_recommendations=[],
            ranked_but_not_selected=[],
            unoptimizable_recommendations=[],
            infeasible_recommendations=[],
            optimization_explanation="Mocked success"
        )
    
    monkeypatch.setattr("api.services.engine_service.run_engine", mock_run_engine)
    
    response = client.post("/recommendations", json={"operational_input": op_in_dict})
    assert response.status_code == 200
    assert response.json()["engine_status"] == EngineStatus.SUCCESS.value

def test_recommendations_no_valid(monkeypatch):
    """Test 3: NO_VALID_RECOMMENDATIONS -> 200"""
    op_in_dict = json.loads(get_base_input().model_dump_json())
    
    def mock_run_engine(*args, **kwargs):
        from src.models import EngineResponse
        from datetime import datetime, timezone
        return EngineResponse(
            response_id="TEST-RESP-2",
            timestamp=datetime.now(timezone.utc),
            engine_status=EngineStatus.NO_VALID_RECOMMENDATIONS,
            selected_recommendations=[],
            ranked_but_not_selected=[],
            unoptimizable_recommendations=[],
            infeasible_recommendations=[],
            optimization_explanation="Mocked no valid"
        )
    
    monkeypatch.setattr("api.services.engine_service.run_engine", mock_run_engine)
    
    response = client.post("/recommendations", json={"operational_input": op_in_dict})
    assert response.status_code == 200
    assert response.json()["engine_status"] == EngineStatus.NO_VALID_RECOMMENDATIONS.value

def test_recommendations_optimization_infeasible(monkeypatch):
    """Test 4: OPTIMIZATION_INFEASIBLE -> 200"""
    op_in_dict = json.loads(get_base_input().model_dump_json())
    
    def mock_run_engine(*args, **kwargs):
        from src.models import EngineResponse
        from datetime import datetime, timezone
        return EngineResponse(
            response_id="TEST-RESP-3",
            timestamp=datetime.now(timezone.utc),
            engine_status=EngineStatus.OPTIMIZATION_INFEASIBLE,
            selected_recommendations=[],
            ranked_but_not_selected=[],
            unoptimizable_recommendations=[],
            infeasible_recommendations=[],
            optimization_explanation="Mocked infeasible"
        )
    
    monkeypatch.setattr("api.services.engine_service.run_engine", mock_run_engine)
    
    response = client.post("/recommendations", json={"operational_input": op_in_dict})
    assert response.status_code == 200
    assert response.json()["engine_status"] == EngineStatus.OPTIMIZATION_INFEASIBLE.value

def test_recommendations_unexpected_engine_failure(monkeypatch):
    """Verify unhandled engine failure -> HTTP 500"""
    op_in_dict = json.loads(get_base_input().model_dump_json())
    
    def mock_run_engine_fail(*args, **kwargs):
        raise ValueError("Engine explosion simulated")
        
    monkeypatch.setattr("api.services.engine_service.run_engine", mock_run_engine_fail)
    
    response = client.post("/recommendations", json={"operational_input": op_in_dict})
    assert response.status_code == 500
    assert response.json()["detail"] == "Unexpected engine failure"


def test_get_recommendations_m01():
    """Verify GET /api/recommendations/M01 -> 200 with fallback data and EngineResponse structure."""
    response = client.get("/api/recommendations/M01")
    if response.status_code == 503:
        pytest.skip("Database is not available")
    assert response.status_code == 200
    data = response.json()
    assert "engine_status" in data
    assert "selected_recommendations" in data
    assert "optimization_explanation" in data

    # Also verify route works without /api prefix
    resp_root = client.get("/recommendations/M01")
    if resp_root.status_code == 503:
        pytest.skip("Database is not available")
    assert resp_root.status_code == 200

