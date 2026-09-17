import pytest
from datetime import date, datetime, timezone
from src.models import (
    MineOperationalInput, ProductionForecast, ProductionTarget, ShortfallRisk,
    EquipmentAvailability, DataSource, EngineStatus, OptimizationConfig
)
from src.engine import run_engine

def get_base_input():
    return MineOperationalInput(
        mine_id="SIM-MINE",
        current_forecast=ProductionForecast(forecast_date=date(2026, 9, 6), predicted_tonnage=800.0),
        target=ProductionTarget(target_date=date(2026, 9, 6), target_tonnage=1000.0),
        shortfall_risk=ShortfallRisk(risk_level="high", expected_shortfall=200.0, probability=0.8),
        equipment_fleet=[
            EquipmentAvailability(equipment_id="EQ-1", equipment_type="Truck", status="Active", available_hours=10),
            EquipmentAvailability(equipment_id="EQ-2", equipment_type="Truck", status="Maintenance", available_hours=0)
        ]
    )

def test_empty_candidates():
    op_in = get_base_input()
    op_in.target.target_tonnage = 800.0 # No deficit
    op_in.shortfall_risk.expected_shortfall = 0.0
    op_in.shortfall_risk.risk_level = "low"
    
    resp = run_engine(op_in, context={})
    assert resp.engine_status == EngineStatus.NO_VALID_RECOMMENDATIONS
    assert len(resp.selected_recommendations) == 0

def test_hard_constraint_failure():
    op_in = get_base_input()
    # EQ-2 is in maintenance. If we try to redeploy it, it should fail the EQ-HARD-01 constraint.
    # We pass it as a candidate explicitly via context.
    context = {"candidate_equipment": [{"equipment_id": "EQ-2", "target_mine_id": "SIM-MINE"}]}
    
    resp = run_engine(op_in, context=context)
    
    assert len(resp.infeasible_recommendations) > 0
    assert any(rec.candidate_id == "CAND-EQUIPMENT_REDEPLOYMENT-SIM-MINE-EQ-2" for rec in resp.infeasible_recommendations)
    assert len(resp.selected_recommendations) == 0

def test_valid_but_missing_impact_data():
    op_in = get_base_input()
    # EQ-1 is valid, but we don't supply `simulated_production_recovery` or anything giving it a production gain.
    context = {
        "candidate_equipment": [{"equipment_id": "EQ-1", "target_mine_id": "SIM-MINE"}],
        "target_mine_info": {"SIM-MINE": {"risk_level": "high", "deficit": 200.0}},
        "equipment_compatibility": {"EQ-1": True}
    }
    
    resp = run_engine(op_in, context=context)
    
    # It should be valid, but unoptimizable.
    assert len(resp.unoptimizable_recommendations) == 1
    assert resp.unoptimizable_recommendations[0].recommendation.recommendation_id == "REC-EQUIPMENT_REDEPLOYMENT-SIM-MINE-EQ-1"
    assert len(resp.selected_recommendations) == 0
    assert resp.engine_status == EngineStatus.PARTIAL_DATA

def test_complete_valid_simulated_scenario_with_conflicts():
    op_in = get_base_input()
    context = {
        "candidate_equipment": [
            {"equipment_id": "EQ-1", "target_mine_id": "SIM-MINE-B"},
            {"equipment_id": "EQ-1", "target_mine_id": "SIM-MINE-C"}
        ],
        "simulated_transport_times": {"EQ-1": 5.0},
        "target_mine_info": {
            "SIM-MINE": {"risk_level": "high", "deficit": 200.0}
        },
        "equipment_compatibility": {"EQ-1": True},
        "verified_capacity": 1000.0
    }
    
    # Give them production gains by mocking the rule engine output impact or using the specific impact keys for redeployment.
    # Let's use production reallocation instead for testing the production objective.
    context["candidate_reallocations"] = [
        {"source_mine_id": "SIM-MINE-B", "target_mine_id": "SIM-MINE", "allocation_amount": 100},
        {"source_mine_id": "SIM-MINE-C", "target_mine_id": "SIM-MINE", "allocation_amount": 100}
    ]
    context["simulated_production_recovery"] = {
        "SIM-MINE-B_to_SIM-MINE": 80.0,
        "SIM-MINE-C_to_SIM-MINE": 120.0
    }
    
    opt_config = OptimizationConfig(
        conflict_rules=[
            ["REC-PRODUCTION_REALLOCATION-SIM-MINE-SIM-MINE-B", "REC-PRODUCTION_REALLOCATION-SIM-MINE-SIM-MINE-C"]
        ]
    )
    
    resp = run_engine(op_in, context=context, optimization_config=opt_config)
    
    assert len(resp.selected_recommendations) == 1
    # Should pick SIM-MINE-C because 120 > 80
    assert resp.selected_recommendations[0].recommendation.recommendation_id == "REC-PRODUCTION_REALLOCATION-SIM-MINE-SIM-MINE-C"
    
    assert len(resp.ranked_but_not_selected) == 1
    assert resp.ranked_but_not_selected[0].recommendation.recommendation_id == "REC-PRODUCTION_REALLOCATION-SIM-MINE-SIM-MINE-B"
    
    # EQ-1 redeployments have no production impact in current logic, so they are unoptimizable.
    assert len(resp.unoptimizable_recommendations) == 2
    
    assert resp.engine_status == EngineStatus.PARTIAL_DATA # Because some are unoptimizable
