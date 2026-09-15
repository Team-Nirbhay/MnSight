import pytest
from datetime import datetime, date, timezone
from pydantic import ValidationError

from src.models import (
    RecommendationType,
    DataSource,
    EquipmentAvailability,
    ProductionForecast,
    ProductionTarget,
    ShortfallRisk,
    MineScheduleInformation,
    BlastingScheduleInformation,
    ConstraintDefinition,
    MineOperationalInput,
    ExpectedImpact,
    ImpactEstimateResult,
    Recommendation,
    EngineResponse,
    EngineStatus
)

def test_equipment_availability_default_source():
    """Test that EquipmentAvailability defaults to VERIFIED_INPUT."""
    eq = EquipmentAvailability(
        equipment_id="EQ-001",
        equipment_type="Excavator",
        status="active",
        available_hours=12.5,
        current_location="Mine-A"
    )
    assert eq.data_source == DataSource.VERIFIED_INPUT

def test_production_forecast_bounds():
    """Test ProductionForecast accepts lower and upper bounds."""
    forecast = ProductionForecast(
        forecast_date=date(2026, 9, 10),
        predicted_tonnage=5000,
        lower_bound_tonnage=4800,
        upper_bound_tonnage=5200
    )
    assert forecast.lower_bound_tonnage == 4800
    assert forecast.data_source == DataSource.MODEL_DERIVED

def test_shortfall_risk_valid():
    risk = ShortfallRisk(
        risk_level="high",
        expected_shortfall=1500.0,
        probability=0.85
    )
    assert risk.probability == 0.85

def test_constraint_definition():
    """Test soft and hard constraints are accurately represented."""
    hard = ConstraintDefinition(
        constraint_id="C-001",
        is_hard_constraint=True,
        description="Must not exceed max vehicle capacity"
    )
    assert hard.is_hard_constraint is True

def test_recommendation_deterministic():
    """Test recommendation where model_confidence_score is absent (deterministic)."""
    rec = Recommendation(
        recommendation_id="REC-101",
        rec_type=RecommendationType.EQUIPMENT_REDEPLOYMENT,
        description="Move excavator to Mine-A",
        target_mine_id="Mine-A",
        impact=ExpectedImpact(
            estimated_production_increase=ImpactEstimateResult(
                metric="Production Increase", value=500.0, unit="MT",
                data_source=DataSource.SIMULATED, calculation_method="test", available=True
            ),
            estimated_cost_impact=ImpactEstimateResult(
                metric="Cost Impact", value=2000.0, unit="USD",
                data_source=DataSource.MODEL_DERIVED, calculation_method="test", available=True
            ),
            estimated_time_to_implement_hours=ImpactEstimateResult(
                metric="Time to Implement", value=4.0, unit="hours",
                data_source=DataSource.SIMULATED, calculation_method="test", available=True
            )
        )
    )
    assert rec.model_confidence_score is None

def test_recommendation_invalid_type():
    with pytest.raises(ValidationError):
        Recommendation(
            recommendation_id="REC-102",
            rec_type="INVALID_TYPE",
            description="Test",
            target_mine_id="Mine-A",
            impact=ExpectedImpact(estimated_production_increase=0, estimated_time_to_implement_hours=0)
        )
