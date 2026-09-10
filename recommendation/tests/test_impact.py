import pytest
from src.models import Recommendation, RecommendationType, ExpectedImpact, DataSource
from src.impact import attach_impacts, estimate_impact

@pytest.fixture
def base_context():
    return {
        "simulated_transport_times": {"EQ-01": 5.5},
        "simulated_schedule_production_gains": {"SHIFT-01": 200.0},
        "simulated_blasting_reschedule_times": {"BLAST-01": 2.0},
        "simulated_production_recovery": {"Mine-B_to_Mine-A": 150.0}
    }

def test_equipment_redeployment_impact(base_context):
    rec = Recommendation(
        recommendation_id="REC-EQUIPMENT_REDEPLOYMENT-Mine-A-EQ-01",
        rec_type=RecommendationType.EQUIPMENT_REDEPLOYMENT,
        description="Redeploy EQ-01",
        target_mine_id="Mine-A"
    )
    
    impact = estimate_impact(rec, base_context)
    
    assert impact.estimated_time_to_implement_hours.available is True
    assert impact.estimated_time_to_implement_hours.value == 5.5
    assert impact.estimated_time_to_implement_hours.data_source == DataSource.SIMULATED
    
    assert impact.estimated_production_increase.available is False
    assert impact.estimated_production_increase.value is None

def test_equipment_redeployment_impact_no_data():
    rec = Recommendation(
        recommendation_id="REC-EQUIPMENT_REDEPLOYMENT-Mine-A-EQ-02",
        rec_type=RecommendationType.EQUIPMENT_REDEPLOYMENT,
        description="Redeploy EQ-02",
        target_mine_id="Mine-A"
    )
    
    impact = estimate_impact(rec, {})
    
    assert impact.estimated_time_to_implement_hours.available is False
    assert impact.estimated_time_to_implement_hours.value is None
    assert impact.estimated_production_increase.available is False

def test_schedule_adjustment_impact(base_context):
    rec = Recommendation(
        recommendation_id="REC-MINE_SCHEDULE_ADJUSTMENT-Mine-A-SHIFT-01",
        rec_type=RecommendationType.MINE_SCHEDULE_ADJUSTMENT,
        description="Adjust SHIFT-01",
        target_mine_id="Mine-A"
    )
    
    impact = estimate_impact(rec, base_context)
    
    assert impact.estimated_production_increase.available is True
    assert impact.estimated_production_increase.value == 200.0
    
    assert impact.estimated_time_to_implement_hours.available is False

def test_blasting_rescheduling_impact(base_context):
    rec = Recommendation(
        recommendation_id="REC-BLASTING_RESCHEDULING-Mine-A-BLAST-01",
        rec_type=RecommendationType.BLASTING_RESCHEDULING,
        description="Reschedule BLAST-01",
        target_mine_id="Mine-A"
    )
    
    impact = estimate_impact(rec, base_context)
    
    assert impact.estimated_time_to_implement_hours.available is True
    assert impact.estimated_time_to_implement_hours.value == 2.0
    
    assert impact.estimated_production_increase.available is False

def test_production_reallocation_impact(base_context):
    rec = Recommendation(
        recommendation_id="REC-PRODUCTION_REALLOCATION-Mine-A-Mine-B",
        rec_type=RecommendationType.PRODUCTION_REALLOCATION,
        description="Reallocate production from Mine-B to Mine-A",
        target_mine_id="Mine-A"
    )
    
    impact = estimate_impact(rec, base_context)
    
    assert impact.estimated_production_increase.available is True
    assert impact.estimated_production_increase.value == 150.0
    assert impact.estimated_production_increase.metric == "Production Recovery"
    
    assert impact.estimated_time_to_implement_hours.available is False
