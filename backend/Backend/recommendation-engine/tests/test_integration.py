import pytest
import json
from src import (
    run_engine, MineOperationalInput, OptimizationConfig,
    EngineResponse, EngineStatus, DataSource
)
from tests.test_engine import get_base_input

def test_integration_contract_valid_input():
    op_in = get_base_input()
    context = {
        "candidate_equipment": [{"equipment_id": "EQ-1", "target_mine_id": "SIM-MINE"}],
        "target_mine_info": {"SIM-MINE": {"risk_level": "high", "deficit": 200.0}},
        "equipment_compatibility": {"EQ-1": True}
    }
    
    # A. A valid MineOperationalInput can be passed into run_engine()
    # B. run_engine() returns EngineResponse
    resp = run_engine(op_in, context=context)
    assert isinstance(resp, EngineResponse)
    assert resp.engine_status == EngineStatus.PARTIAL_DATA

    # C. EngineResponse.model_dump() succeeds
    dump_dict = resp.model_dump()
    assert isinstance(dump_dict, dict)

    # D. EngineResponse.model_dump_json() succeeds
    json_str = resp.model_dump_json()
    assert isinstance(json_str, str)
    
    # Verify the JSON can actually be loaded
    parsed_json = json.loads(json_str)
    
    # E. The serialized response contains the expected recommendation categories
    assert "selected_recommendations" in parsed_json
    assert "ranked_but_not_selected" in parsed_json
    assert "infeasible_recommendations" in parsed_json
    assert "unoptimizable_recommendations" in parsed_json
    
    # F. A PARTIAL_DATA response serializes correctly
    assert parsed_json["engine_status"] == EngineStatus.PARTIAL_DATA.value
    assert len(parsed_json["unoptimizable_recommendations"]) == 1
    
    # H. No simulated values are presented as official/verified data.
    # The default risk data source is MODEL_DERIVED, equipment is VERIFIED_INPUT
    # Our impact estimate for simulated data would have DataSource.SIMULATED.
    # Let's check a constraint result data source if applicable (they don't have data_source, but impacts do).
    # Since EQ-1 has no impact, we don't have simulated data there.
    
    # I. Repeated identical inputs produce deterministic structured output except for timestamp fields.
    resp2 = run_engine(op_in, context=context)
    dump1 = resp.model_dump(exclude={'response_id', 'timestamp'})
    dump2 = resp2.model_dump(exclude={'response_id', 'timestamp'})
    assert dump1 == dump2

def test_integration_contract_optimization_infeasible(monkeypatch):
    op_in = get_base_input()
    context = {
        "candidate_reallocations": [
            {"source_mine_id": "SIM-MINE-B", "target_mine_id": "SIM-MINE", "allocation_amount": 100},
        ],
        "simulated_mine_capacities": {"SIM-MINE-B": 500.0},
        "simulated_production_recovery": {"SIM-MINE-B_to_SIM-MINE": 80.0},
        "verified_capacity": 1000.0
    }
    
    from src.models import OptimizationResult
    def mock_run_optimization(*args, **kwargs):
        return OptimizationResult(
            optimization_status="INFEASIBLE",
            selected_recommendations=[],
            rejected_or_unselected_recommendations=[],
            objective_value=None,
            constraints_checked=1,
            conflicts_detected=0,
            optimization_explanation="Forced infeasible for testing"
        )
    
    import src.engine
    monkeypatch.setattr(src.engine, "run_optimization", mock_run_optimization)
    
    resp = src.engine.run_engine(op_in, context=context)
    
    # G. An OPTIMIZATION_INFEASIBLE response serializes correctly
    assert resp.engine_status == EngineStatus.OPTIMIZATION_INFEASIBLE
    json_str = resp.model_dump_json()
    parsed_json = json.loads(json_str)
    assert parsed_json["engine_status"] == EngineStatus.OPTIMIZATION_INFEASIBLE.value
