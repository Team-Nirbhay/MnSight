from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field

from src.models import (
    ConstraintType,
    ConstraintResult,
    RecommendationType,
    EquipmentAvailability,
)

class CandidateAction(BaseModel):
    action_type: str  # RecommendationType value
    parameters: Dict[str, Any] = Field(default_factory=dict)
    
class BaseConstraint:
    constraint_id: str
    constraint_type: ConstraintType
    description: str
    
    def __init__(self, constraint_id: str, constraint_type: ConstraintType, description: str):
        self.constraint_id = constraint_id
        self.constraint_type = constraint_type
        self.description = description
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        raise NotImplementedError

# -------------------------------------------------------------------
# EQUIPMENT CONSTRAINTS
# -------------------------------------------------------------------

class EquipmentMaintenanceConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "EQ-HARD-01", 
            ConstraintType.HARD, 
            "Equipment under maintenance cannot be redeployed."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.EQUIPMENT_REDEPLOYMENT.value:
            eq_id = action.parameters.get("equipment_id")
            equipment_list: List[EquipmentAvailability] = context.get("equipment_fleet", [])
            for eq in equipment_list:
                if eq.equipment_id == eq_id and eq.status.lower() == "maintenance":
                    return ConstraintResult(
                        constraint_id=self.constraint_id, 
                        constraint_type=self.constraint_type, 
                        passed=False, 
                        reason=f"Equipment '{eq_id}' is under maintenance and cannot be redeployed."
                    )
            # Also check direct parameter status flag if passed
            if action.parameters.get("status", "").lower() == "maintenance":
                return ConstraintResult(
                    constraint_id=self.constraint_id,
                    constraint_type=self.constraint_type,
                    passed=False,
                    reason=f"Equipment '{eq_id}' is under maintenance."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="Equipment is not under maintenance."
        )

class EquipmentDoubleAssignmentConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "EQ-HARD-02", 
            ConstraintType.HARD, 
            "Equipment cannot be assigned to two locations at the same time."
        )
    
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.EQUIPMENT_REDEPLOYMENT.value:
            eq_id = action.parameters.get("equipment_id")
            active_assignments = context.get("active_assignments", [])
            if eq_id in active_assignments:
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason=f"Equipment '{eq_id}' is already actively assigned to another location/operation."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="No double assignment collision detected."
        )

class EquipmentAvailabilityConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "EQ-HARD-03", 
            ConstraintType.HARD, 
            "Equipment must be available and operational."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.EQUIPMENT_REDEPLOYMENT.value:
            eq_id = action.parameters.get("equipment_id")
            equipment_list: List[EquipmentAvailability] = context.get("equipment_fleet", [])
            found = False
            for eq in equipment_list:
                if eq.equipment_id == eq_id:
                    found = True
                    if eq.status.lower() in ["unavailable", "decommissioned"]:
                        return ConstraintResult(
                            constraint_id=self.constraint_id,
                            constraint_type=self.constraint_type,
                            passed=False,
                            reason=f"Equipment '{eq_id}' status is '{eq.status}'."
                        )
                    if eq.available_hours <= 0:
                        return ConstraintResult(
                            constraint_id=self.constraint_id,
                            constraint_type=self.constraint_type,
                            passed=False,
                            reason=f"Equipment '{eq_id}' has 0 available hours."
                        )
                    break
            if not found and "equipment_fleet" in context:
                return ConstraintResult(
                    constraint_id=self.constraint_id,
                    constraint_type=self.constraint_type,
                    passed=False,
                    reason=f"Equipment '{eq_id}' was not found in the equipment fleet."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="Equipment availability confirmed."
        )

class EquipmentCompatibilityConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "EQ-HARD-04", 
            ConstraintType.HARD, 
            "Equipment compatibility information must exist and verify compatibility before claiming compatibility."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.EQUIPMENT_REDEPLOYMENT.value:
            eq_id = action.parameters.get("equipment_id")
            compat_matrix = context.get("equipment_compatibility")
            if compat_matrix is None:
                return ConstraintResult(
                    constraint_id=self.constraint_id,
                    constraint_type=self.constraint_type,
                    passed=False,
                    reason=f"Equipment compatibility information is missing from operational context."
                )
            if eq_id not in compat_matrix:
                return ConstraintResult(
                    constraint_id=self.constraint_id,
                    constraint_type=self.constraint_type,
                    passed=False,
                    reason=f"No compatibility records found for equipment '{eq_id}'."
                )
            target_op = action.parameters.get("target_operation", action.parameters.get("target_mine_id"))
            compat_info = compat_matrix[eq_id]
            # compat_info can be a list of compatible mine IDs/operations or a boolean
            if isinstance(compat_info, list):
                if target_op not in compat_info:
                    return ConstraintResult(
                        constraint_id=self.constraint_id,
                        constraint_type=self.constraint_type,
                        passed=False,
                        reason=f"Equipment '{eq_id}' is not compatible with target '{target_op}'."
                    )
            elif isinstance(compat_info, bool) and not compat_info:
                return ConstraintResult(
                    constraint_id=self.constraint_id,
                    constraint_type=self.constraint_type,
                    passed=False,
                    reason=f"Equipment '{eq_id}' is marked as incompatible with proposed operation."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="Equipment compatibility verified."
        )

# -------------------------------------------------------------------
# SCHEDULING CONSTRAINTS
# -------------------------------------------------------------------

class ScheduleDataAvailabilityConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "SCH-HARD-01", 
            ConstraintType.HARD, 
            "Required verified shift schedule data must exist."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.MINE_SCHEDULE_ADJUSTMENT.value:
            schedules = context.get("shift_schedules") or context.get("schedules")
            if not schedules:
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason="Required verified shift scheduling data is unavailable for evaluation."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="Verified schedule data is available."
        )

class ScheduleConflictConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "SCH-HARD-02", 
            ConstraintType.HARD, 
            "Proposed schedule adjustment must not create a known scheduling conflict."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.MINE_SCHEDULE_ADJUSTMENT.value:
            shift_id = action.parameters.get("shift_id")
            known_conflicts = context.get("known_conflicts", [])
            if shift_id in known_conflicts or action.parameters.get("creates_conflict", False):
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason=f"Proposed schedule adjustment for shift '{shift_id}' creates a known schedule conflict."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="No schedule conflicts detected."
        )

# Backward compatibility alias
OverlappingShiftConstraint = ScheduleConflictConstraint

class WorkerResourceDataConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "SCH-HARD-03", 
            ConstraintType.HARD, 
            "Required workforce and resource information must exist."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.MINE_SCHEDULE_ADJUSTMENT.value:
            if "workforce_data" not in context and "workers_available" not in context:
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason="Required workforce/resource information is unavailable."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="Workforce information is available."
        )

class WorkerAvailabilityConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "SCH-SOFT-01", 
            ConstraintType.SOFT, 
            "Prefer schedules that align with optimal workforce availability."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.MINE_SCHEDULE_ADJUSTMENT.value:
            workers_available = context.get("workers_available", True)
            if not workers_available or action.parameters.get("workforce_constrained", False):
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason="Action trades off optimal worker availability (sub-optimal staffing recorded as soft penalty)."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="Optimal workforce availability aligned."
        )

# -------------------------------------------------------------------
# BLASTING CONSTRAINTS
# -------------------------------------------------------------------

class BlastingModificationConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "BLST-HARD-01", 
            ConstraintType.HARD, 
            "System must never generate or modify blasting parameters; only rescheduling timing of planned blasts is permitted."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.BLASTING_RESCHEDULING.value:
            forbidden_keys = [
                "explosive_quantity", 
                "charge_parameters", 
                "initiation_parameters", 
                "burden", 
                "spacing",
                "modifies_parameters"
            ]
            for key in forbidden_keys:
                if key in action.parameters and action.parameters[key] is not None:
                    if key == "modifies_parameters" and not action.parameters[key]:
                        continue
                    return ConstraintResult(
                        constraint_id=self.constraint_id, 
                        constraint_type=self.constraint_type, 
                        passed=False, 
                        reason=f"Action attempts to modify blasting parameters (detected '{key}'), which is strictly forbidden."
                    )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="Action only recommends timing review/rescheduling without modifying blast design parameters."
        )

class BlastingSafetyConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "BLST-HARD-02", 
            ConstraintType.HARD, 
            "Must respect applicable mining safety and authorized operational clearance before recommending rescheduling."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.BLASTING_RESCHEDULING.value:
            safety_clearance = context.get("safety_clearance_granted", None)
            if safety_clearance is False:
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason="Safety/authorization clearance explicitly denied for this blasting rescheduling."
                )
            if safety_clearance is None:
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason="Required verified safety/authorization clearance information is unavailable."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="Verified safety and authorization clearance validated."
        )

class BlastingExistenceConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "BLST-HARD-03", 
            ConstraintType.HARD, 
            "Recommendation can only review/reschedule an existing planned blast."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.BLASTING_RESCHEDULING.value:
            blast_id = action.parameters.get("blast_id")
            planned_blasts = context.get("planned_blasts", [])
            if planned_blasts and blast_id not in planned_blasts:
                return ConstraintResult(
                    constraint_id=self.constraint_id,
                    constraint_type=self.constraint_type,
                    passed=False,
                    reason=f"Blast '{blast_id}' is not an existing planned blast."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id,
            constraint_type=self.constraint_type,
            passed=True,
            reason="Target blast is an existing planned blast."
        )

# -------------------------------------------------------------------
# PRODUCTION CONSTRAINTS
# -------------------------------------------------------------------

class ProductionCapacityConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "PROD-HARD-01", 
            ConstraintType.HARD, 
            "Production allocation cannot exceed available/verified capacity."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.PRODUCTION_REALLOCATION.value:
            allocation = action.parameters.get("allocation_amount", 0)
            capacity = context.get("verified_capacity", None)
            if capacity is None:
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason="Verified capacity data is unavailable; cannot reallocate production without verified capacity."
                )
            if allocation > capacity:
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason=f"Proposed allocation ({allocation} MT) exceeds verified capacity ({capacity} MT)."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="Production allocation is within verified capacity."
        )

class SourceMineConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "PROD-HARD-02", 
            ConstraintType.HARD, 
            "Reallocation must ensure source mine does not violate applicable production constraints."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.PRODUCTION_REALLOCATION.value:
            if context.get("source_mine_constraint_violated", False) or action.parameters.get("violates_source_constraints", False):
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason="Source mine production constraint violated by proposed reallocation."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="Source mine production constraints respected."
        )

class SourceShortfallConstraint(BaseConstraint):
    def __init__(self):
        super().__init__(
            "PROD-SOFT-01", 
            ConstraintType.SOFT, 
            "Reallocating production should minimize shortfall at the source mine."
        )
        
    def evaluate(self, action: CandidateAction, context: Dict[str, Any]) -> ConstraintResult:
        if action.action_type == RecommendationType.PRODUCTION_REALLOCATION.value:
            creates_shortfall = action.parameters.get("creates_source_shortfall", False) or context.get("source_mine_shortfall_created", False)
            if creates_shortfall:
                return ConstraintResult(
                    constraint_id=self.constraint_id, 
                    constraint_type=self.constraint_type, 
                    passed=False, 
                    reason="Reallocation creates a shortfall at the source mine (recorded as soft trade-off)."
                )
        return ConstraintResult(
            constraint_id=self.constraint_id, 
            constraint_type=self.constraint_type, 
            passed=True, 
            reason="No shortfall created at source mine."
        )

# -------------------------------------------------------------------
# EVALUATION HELPERS
# -------------------------------------------------------------------

def get_constraints_for_action_type(action_type: str) -> List[BaseConstraint]:
    """Returns the ordered list of applicable constraints for a given action type."""
    if action_type == RecommendationType.EQUIPMENT_REDEPLOYMENT.value:
        return [
            EquipmentMaintenanceConstraint(),
            EquipmentDoubleAssignmentConstraint(),
            EquipmentAvailabilityConstraint(),
            EquipmentCompatibilityConstraint(),
        ]
    elif action_type == RecommendationType.MINE_SCHEDULE_ADJUSTMENT.value:
        return [
            ScheduleDataAvailabilityConstraint(),
            ScheduleConflictConstraint(),
            WorkerResourceDataConstraint(),
            WorkerAvailabilityConstraint(),
        ]
    elif action_type == RecommendationType.BLASTING_RESCHEDULING.value:
        return [
            BlastingModificationConstraint(),
            BlastingSafetyConstraint(),
            BlastingExistenceConstraint(),
        ]
    elif action_type == RecommendationType.PRODUCTION_REALLOCATION.value:
        return [
            ProductionCapacityConstraint(),
            SourceMineConstraint(),
            SourceShortfallConstraint(),
        ]
    return []

def evaluate_all_constraints(
    action: CandidateAction, 
    context: Dict[str, Any], 
    constraints: Optional[List[BaseConstraint]] = None
) -> List[ConstraintResult]:
    """Evaluates a candidate action against a list of constraints (or all applicable for the action type)."""
    if constraints is None:
        constraints = get_constraints_for_action_type(action.action_type)
    return [constraint.evaluate(action, context) for constraint in constraints]
