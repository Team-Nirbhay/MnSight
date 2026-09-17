import pytest
from src.constraints import (
    CandidateAction, 
    ConstraintType,
    EquipmentMaintenanceConstraint,
    EquipmentDoubleAssignmentConstraint,
    OverlappingShiftConstraint,
    BlastingModificationConstraint,
    BlastingSafetyConstraint,
    ProductionCapacityConstraint,
    SourceShortfallConstraint,
    evaluate_all_constraints
)
from src.models import EquipmentAvailability 

def test_equipment_maintenance_constraint_fail():
    action = CandidateAction(action_type="EQUIPMENT_REDEPLOYMENT", parameters={"equipment_id": "EQ-100"})
    eq = EquipmentAvailability(
        equipment_id="EQ-100",
        equipment_type="Excavator",
        status="maintenance",
        available_hours=0,
        current_location="Mine-A",
        data_source="VERIFIED_INPUT"
    )
    context = {"equipment_fleet": [eq]}
    constraint = EquipmentMaintenanceConstraint()
    result = constraint.evaluate(action, context)
    
    assert result.passed is False
    assert result.constraint_type == ConstraintType.HARD

def test_equipment_double_assignment_constraint_fail():
    action = CandidateAction(action_type="EQUIPMENT_REDEPLOYMENT", parameters={"equipment_id": "EQ-100"})
    context = {"active_assignments": ["EQ-100"]}
    constraint = EquipmentDoubleAssignmentConstraint()
    result = constraint.evaluate(action, context)
    
    assert result.passed is False

def test_blasting_modification_constraint_fail():
    action = CandidateAction(action_type="BLASTING_RESCHEDULING", parameters={"modifies_parameters": True})
    constraint = BlastingModificationConstraint()
    result = constraint.evaluate(action, {})
    
    assert result.passed is False
    assert result.constraint_type == ConstraintType.HARD
    assert "attempts to modify blasting parameters" in result.reason

def test_blasting_safety_constraint_missing_data():
    action = CandidateAction(action_type="BLASTING_RESCHEDULING", parameters={})
    constraint = BlastingSafetyConstraint()
    result = constraint.evaluate(action, {}) 
    
    assert result.passed is False
    assert "unavailable" in result.reason

def test_production_capacity_constraint_pass():
    action = CandidateAction(action_type="PRODUCTION_REALLOCATION", parameters={"allocation_amount": 500})
    context = {"verified_capacity": 1000}
    constraint = ProductionCapacityConstraint()
    result = constraint.evaluate(action, context)
    
    assert result.passed is True

def test_source_shortfall_soft_constraint():
    action = CandidateAction(action_type="PRODUCTION_REALLOCATION", parameters={"creates_source_shortfall": True})
    constraint = SourceShortfallConstraint()
    result = constraint.evaluate(action, {})
    
    assert result.passed is False
    assert result.constraint_type == ConstraintType.SOFT

def test_evaluate_all_constraints():
    action = CandidateAction(action_type="EQUIPMENT_REDEPLOYMENT", parameters={"equipment_id": "EQ-200"})
    context = {"active_assignments": []} # EQ-200 is free
    
    constraints = [
        EquipmentDoubleAssignmentConstraint(),
        BlastingModificationConstraint() # Should trivially pass since it's not a blasting action
    ]
    
    results = evaluate_all_constraints(action, context, constraints)
    assert len(results) == 2
    assert all(r.passed for r in results)
