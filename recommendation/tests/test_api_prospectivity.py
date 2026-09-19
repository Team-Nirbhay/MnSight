"""
Tests for MT4 Prospectivity Backend API Routes:
- GET /api/prospectivity (Frontend Contract endpoint)
- GET /prospectivity (Mines service endpoint)
"""

from fastapi.testclient import TestClient
from api.main import app
from shared.mnsight_io.schemas.prospectivity import ProspectivityResult, ProspectivityClass

client = TestClient(app)


def test_api_prospectivity_endpoint_success():
    """12 & 13. Verifies /api/prospectivity returns 357 valid ProspectivityResult records."""
    response = client.get("/api/prospectivity")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 357

    for record in data:
        # Validate against shared ProspectivityResult contract
        parsed = ProspectivityResult(**record)
        assert parsed.record_id.startswith("CELL_")
        assert 0.0 <= parsed.prospectivity_score <= 100.0
        assert parsed.prospectivity_class in {
            ProspectivityClass.LOW,
            ProspectivityClass.MEDIUM,
            ProspectivityClass.HIGH,
        }
        assert parsed.model_version == "mt4-demo-rf-v1"
        assert parsed.schema_version == "1.0"


def test_mines_prospectivity_endpoint_reports_demo():
    """Verifies /prospectivity returns metadata indicating DEMO prospectivity status."""
    response = client.get("/prospectivity")
    assert response.status_code == 200
    data = response.json()
    assert data["available"] is True
    assert data["mine_id"] == "BALAGHAT-AOI-357"
    assert "DEMO" in data["model_name"]
    assert "NOT VALIDATED GEOLOGICAL PROSPECTIVITY" in data["message"]
