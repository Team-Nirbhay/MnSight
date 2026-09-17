import pytest
from datetime import date, datetime, timezone

from src.models import (
    RecommendationType,
    DataSource,
    ConstraintType,
    MineOperationalInput,
    ProductionForecast,
    ProductionTarget,
    ShortfallRisk,
    EquipmentAvailability,
    MineScheduleInformation,
    BlastingScheduleInformation,
    ExpectedImpact,
)
from src.rules import generate_recommendations, evaluate_rules


@pytest.fixture
def base_operational_input():
    return MineOperationalInput(
        mine_id="Mine-A",
        current_forecast=ProductionForecast(
            forecast_date=date(2026, 9, 10),
            predicted_tonnage=4500.0,
            lower_bound_tonnage=4200.0,
            upper_bound_tonnage=4800.0,
            data_source=DataSource.MODEL_DERIVED,
        ),
        target=ProductionTarget(
            target_date=date(2026, 9, 10),
            target_tonnage=5000.0,
            priority=1,
            data_source=DataSource.VERIFIED_INPUT,
        ),
        shortfall_risk=ShortfallRisk(
            risk_level="high",
            expected_shortfall=500.0,
            probability=0.8,
            data_source=DataSource.MODEL_DERIVED,
        ),
        equipment_fleet=[
            EquipmentAvailability(
                equipment_id="EQ-01",
                equipment_type="Excavator",
                status="active",
                available_hours=16.0,
                current_location="Mine-B",
                data_source=DataSource.VERIFIED_INPUT,
            )
        ],
        schedules=[
            MineScheduleInformation(
                shift_id="SHIFT-01",
                shift_date=date(2026, 9, 10),
                start_time=datetime(2026, 9, 10, 6, 0, tzinfo=timezone.utc),
                end_time=datetime(2026, 9, 10, 14, 0, tzinfo=timezone.utc),
                assigned_workers=15,
                data_source=DataSource.VERIFIED_INPUT,
            )
        ],
        blasting_schedules=[
            BlastingScheduleInformation(
                blast_id="BLAST-01",
                scheduled_time=datetime(2026, 9, 10, 15, 0, tzinfo=timezone.utc),
                location="Pit-North-Sec3",
                data_source=DataSource.VERIFIED_INPUT,
            )
        ],
    )


def test_valid_equipment_redeployment(base_operational_input):
    """Test that a valid equipment candidate passing all hard constraints is accepted."""
    context = {
        "equipment_compatibility": {"EQ-01": ["Mine-A"]},
        "active_assignments": [],
    }
    result = generate_recommendations(base_operational_input, context)
    assert len(result.valid_recommendations) >= 1
    
    eq_recs = [r for r in result.valid_recommendations if r.rec_type == RecommendationType.EQUIPMENT_REDEPLOYMENT]
    assert len(eq_recs) == 1
    rec = eq_recs[0]
    assert rec.target_mine_id == "Mine-A"
    assert rec.model_confidence_score is None  # Deterministic; not fabricated
    assert all(c.passed for c in rec.constraint_evaluation_results if c.constraint_type == ConstraintType.HARD)


def test_equipment_under_maintenance_rejected(base_operational_input):
    """Test that equipment under maintenance is rejected by EQ-HARD-01."""
    base_operational_input.equipment_fleet[0].status = "maintenance"
    context = {
        "equipment_compatibility": {"EQ-01": ["Mine-A"]},
        "active_assignments": [],
    }
    result = generate_recommendations(base_operational_input, context)
    eq_valid = [r for r in result.valid_recommendations if r.rec_type == RecommendationType.EQUIPMENT_REDEPLOYMENT]
    assert len(eq_valid) == 0

    eq_rejected = [r for r in result.rejected_recommendations if r.rec_type == RecommendationType.EQUIPMENT_REDEPLOYMENT]
    assert len(eq_rejected) == 1
    assert any(c.constraint_id == "EQ-HARD-01" for c in eq_rejected[0].failed_constraints)


def test_equipment_double_assignment_rejected(base_operational_input):
    """Test that equipment already assigned elsewhere is rejected by EQ-HARD-02."""
    context = {
        "equipment_compatibility": {"EQ-01": ["Mine-A"]},
        "active_assignments": ["EQ-01"],  # Collision!
    }
    result = generate_recommendations(base_operational_input, context)
    eq_valid = [r for r in result.valid_recommendations if r.rec_type == RecommendationType.EQUIPMENT_REDEPLOYMENT]
    assert len(eq_valid) == 0

    eq_rejected = [r for r in result.rejected_recommendations if r.rec_type == RecommendationType.EQUIPMENT_REDEPLOYMENT]
    assert len(eq_rejected) == 1
    assert any(c.constraint_id == "EQ-HARD-02" for c in eq_rejected[0].failed_constraints)


def test_equipment_missing_compatibility_rejected(base_operational_input):
    """Test that missing compatibility data causes hard rejection by EQ-HARD-04."""
    context = {
        "active_assignments": [],
        # equipment_compatibility omitted intentionally
    }
    result = generate_recommendations(base_operational_input, context)
    eq_valid = [r for r in result.valid_recommendations if r.rec_type == RecommendationType.EQUIPMENT_REDEPLOYMENT]
    assert len(eq_valid) == 0

    eq_rejected = [r for r in result.rejected_recommendations if r.rec_type == RecommendationType.EQUIPMENT_REDEPLOYMENT]
    assert len(eq_rejected) == 1
    assert any(c.constraint_id == "EQ-HARD-04" for c in eq_rejected[0].failed_constraints)


def test_valid_schedule_adjustment(base_operational_input):
    """Test valid schedule adjustment with schedule and workforce data present."""
    context = {
        "candidate_schedule_adjustments": [{
            "shift_id": "SHIFT-01",
            "target_mine_id": "Mine-A",
        }],
        "shift_schedules": base_operational_input.schedules,
        "workforce_data": True,
        "known_conflicts": [],
    }
    result = generate_recommendations(base_operational_input, context)
    sch_valid = [r for r in result.valid_recommendations if r.rec_type == RecommendationType.MINE_SCHEDULE_ADJUSTMENT]
    assert len(sch_valid) == 1
    assert sch_valid[0].target_mine_id == "Mine-A"


def test_schedule_conflict_rejected(base_operational_input):
    """Test schedule adjustment rejected when a known conflict exists."""
    context = {
        "candidate_schedule_adjustments": [{
            "shift_id": "SHIFT-01",
            "target_mine_id": "Mine-A",
        }],
        "shift_schedules": base_operational_input.schedules,
        "workforce_data": True,
        "known_conflicts": ["SHIFT-01"],  # Conflict!
    }
    result = generate_recommendations(base_operational_input, context)
    sch_valid = [r for r in result.valid_recommendations if r.rec_type == RecommendationType.MINE_SCHEDULE_ADJUSTMENT]
    assert len(sch_valid) == 0

    sch_rejected = [r for r in result.rejected_recommendations if r.rec_type == RecommendationType.MINE_SCHEDULE_ADJUSTMENT]
    assert len(sch_rejected) == 1
    assert any(c.constraint_id == "SCH-HARD-02" for c in sch_rejected[0].failed_constraints)


def test_blasting_rescheduling_missing_safety_auth_rejected(base_operational_input):
    """Test that missing safety clearance causes rejection of blasting rescheduling."""
    context = {
        "candidate_blasting_reschedules": [{
            "blast_id": "BLAST-01",
            "target_mine_id": "Mine-A",
        }],
        "planned_blasts": ["BLAST-01"],
        # safety_clearance_granted omitted intentionally
    }
    result = generate_recommendations(base_operational_input, context)
    blst_valid = [r for r in result.valid_recommendations if r.rec_type == RecommendationType.BLASTING_RESCHEDULING]
    assert len(blst_valid) == 0

    blst_rejected = [r for r in result.rejected_recommendations if r.rec_type == RecommendationType.BLASTING_RESCHEDULING]
    assert len(blst_rejected) == 1
    assert any(c.constraint_id == "BLST-HARD-02" for c in blst_rejected[0].failed_constraints)


def test_blasting_parameter_modification_rejected(base_operational_input):
    """Test that attempts to generate or modify blasting parameters are rejected."""
    context = {
        "candidate_blasting_reschedules": [{
            "blast_id": "BLAST-01",
            "target_mine_id": "Mine-A",
            "explosive_quantity": 250.0,  # FORBIDDEN parameter
        }],
        "planned_blasts": ["BLAST-01"],
        "safety_clearance_granted": True,
    }
    result = generate_recommendations(base_operational_input, context)
    blst_valid = [r for r in result.valid_recommendations if r.rec_type == RecommendationType.BLASTING_RESCHEDULING]
    assert len(blst_valid) == 0

    blst_rejected = [r for r in result.rejected_recommendations if r.rec_type == RecommendationType.BLASTING_RESCHEDULING]
    assert len(blst_rejected) == 1
    assert any(c.constraint_id == "BLST-HARD-01" for c in blst_rejected[0].failed_constraints)


def test_production_reallocation_missing_capacity_rejected(base_operational_input):
    """Test that production reallocation without verified capacity is rejected."""
    context = {
        "candidate_reallocations": [{
            "source_mine_id": "Mine-B",
            "target_mine_id": "Mine-A",
            "allocation_amount": 300.0,
        }],
        # verified_capacity is None / omitted
    }
    result = generate_recommendations(base_operational_input, context)
    prod_valid = [r for r in result.valid_recommendations if r.rec_type == RecommendationType.PRODUCTION_REALLOCATION]
    assert len(prod_valid) == 0

    prod_rejected = [r for r in result.rejected_recommendations if r.rec_type == RecommendationType.PRODUCTION_REALLOCATION]
    assert len(prod_rejected) == 1
    assert any(c.constraint_id == "PROD-HARD-01" for c in prod_rejected[0].failed_constraints)


def test_production_reallocation_creates_source_shortfall_accepted_with_soft_constraint(base_operational_input):
    """Test that soft constraint violations (source shortfall) do NOT reject the candidate."""
    context = {
        "candidate_reallocations": [{
            "source_mine_id": "Mine-B",
            "target_mine_id": "Mine-A",
            "allocation_amount": 300.0,
            "creates_source_shortfall": True,  # Soft penalty trigger
        }],
        "verified_capacity": 500.0,
    }
    result = generate_recommendations(base_operational_input, context)
    prod_valid = [r for r in result.valid_recommendations if r.rec_type == RecommendationType.PRODUCTION_REALLOCATION]
    assert len(prod_valid) == 1
    rec = prod_valid[0]

    # Verify soft constraint is recorded as failed, but hard constraints passed
    soft_results = [c for c in rec.constraint_evaluation_results if c.constraint_type == ConstraintType.SOFT]
    assert len(soft_results) >= 1
    assert any(c.constraint_id == "PROD-SOFT-01" and not c.passed for c in soft_results)


def test_deterministic_output(base_operational_input):
    """Test that identical input and context produce strictly deterministic output."""
    context = {
        "equipment_compatibility": {"EQ-01": ["Mine-A"]},
        "active_assignments": [],
        "shift_schedules": base_operational_input.schedules,
        "workforce_data": True,
        "planned_blasts": ["BLAST-01"],
        "safety_clearance_granted": True,
        "candidate_reallocations": [{
            "source_mine_id": "Mine-B",
            "target_mine_id": "Mine-A",
            "allocation_amount": 200.0,
        }],
        "verified_capacity": 400.0,
    }

    run_1 = generate_recommendations(base_operational_input, context)
    run_2 = generate_recommendations(base_operational_input, context)

    assert len(run_1.valid_recommendations) == len(run_2.valid_recommendations)
    assert len(run_1.rejected_recommendations) == len(run_2.rejected_recommendations)

    for r1, r2 in zip(run_1.valid_recommendations, run_2.valid_recommendations):
        assert r1.recommendation_id == r2.recommendation_id
        assert r1.rec_type == r2.rec_type
        assert r1.description == r2.description
        assert len(r1.constraint_evaluation_results) == len(r2.constraint_evaluation_results)
