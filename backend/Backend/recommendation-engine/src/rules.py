"""
Module: rules
Responsibility: Define and evaluate business rules to generate candidate recommendations
strictly adhering to the constraint framework.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timezone

from src.models import (
    RecommendationType,
    ConstraintType,
    ConstraintResult,
    MineOperationalInput,
    ExpectedImpact,
    Recommendation,
    RejectedRecommendation,
    RuleEngineResult,
)
from src.constraints import (
    CandidateAction,
    get_constraints_for_action_type,
    evaluate_all_constraints,
)

def is_shortfall_condition_present(operational_input: MineOperationalInput, context: Dict[str, Any]) -> bool:
    """
    Checks if operational conditions warrant generating recommendations.
    Recommendations are generated when shortfall risk exists, target exceeds forecast,
    or context explicitly flags an operational bottleneck/request.
    """
    if context.get("force_rule_evaluation", False):
        return True
    
    target_deficit = operational_input.target.target_tonnage > operational_input.current_forecast.predicted_tonnage
    risk_indicated = operational_input.shortfall_risk.expected_shortfall > 0 or \
                     operational_input.shortfall_risk.risk_level.lower() in ["medium", "high", "critical"]
    
    context_indicated = (
        bool(context.get("candidate_equipment")) or
        bool(context.get("candidate_schedule_adjustments")) or
        bool(context.get("candidate_blasting_reschedules")) or
        bool(context.get("candidate_reallocations"))
    )

    return target_deficit or risk_indicated or context_indicated


def evaluate_action_candidate(
    candidate_id: str,
    action: CandidateAction,
    target_mine_id: str,
    description: str,
    context: Dict[str, Any],
    impact: Optional[ExpectedImpact] = None,
) -> tuple[Optional[Recommendation], Optional[RejectedRecommendation]]:
    """
    Evaluates a single candidate action against all applicable constraints for its action type.
    Rejects immediately if ANY hard constraint fails, never returning it as a valid recommendation.
    Preserves soft constraints on accepted recommendations.
    """
    rec_type = RecommendationType(action.action_type)
    constraints = get_constraints_for_action_type(action.action_type)
    eval_results = evaluate_all_constraints(action, context, constraints)
    
    hard_failures = [r for r in eval_results if (r.constraint_type == ConstraintType.HARD and not r.passed)]
    
    if hard_failures:
        failure_reasons = "; ".join(f"[{f.constraint_id}]: {f.reason}" for f in hard_failures)
        rejected = RejectedRecommendation(
            candidate_id=candidate_id,
            rec_type=rec_type,
            description=description,
            target_mine_id=target_mine_id,
            failed_constraints=hard_failures,
            rejection_reason=failure_reasons,
        )
        return None, rejected

    # No hard constraint failed. Soft constraints are recorded on the recommendation.
    # Impact values are left unavailable (None) if not provided from verified sources.
    actual_impact = impact if impact is not None else ExpectedImpact()

    valid_rec = Recommendation(
        recommendation_id=candidate_id.replace("CAND-", "REC-"),
        rec_type=rec_type,
        description=description,
        target_mine_id=target_mine_id,
        impact=actual_impact,
        model_confidence_score=None,  # Deterministic rule engine; no arbitrary confidence
        constraint_evaluation_results=eval_results,
    )
    return valid_rec, None


def evaluate_equipment_rules(
    operational_input: MineOperationalInput,
    context: Dict[str, Any],
) -> tuple[List[Recommendation], List[RejectedRecommendation]]:
    """Generates and evaluates EQUIPMENT_REDEPLOYMENT candidate actions."""
    valid_recs: List[Recommendation] = []
    rejected_recs: List[RejectedRecommendation] = []

    # Merge fleet from input and any candidate equipment provided in context
    candidates: List[Dict[str, Any]] = []
    if "candidate_equipment" in context:
        for item in context["candidate_equipment"]:
            if isinstance(item, dict):
                candidates.append(item)
            else:
                candidates.append({"equipment_id": str(item)})
    else:
        for eq in operational_input.equipment_fleet:
            candidates.append({
                "equipment_id": eq.equipment_id,
                "equipment_type": eq.equipment_type,
                "status": eq.status,
                "current_location": eq.current_location,
            })

    # Sort deterministically by equipment_id
    candidates.sort(key=lambda x: str(x.get("equipment_id", "")))

    for cand in candidates:
        eq_id = cand.get("equipment_id")
        if not eq_id:
            continue
        
        target_mine = cand.get("target_mine_id", operational_input.mine_id)
        candidate_id = f"CAND-EQUIPMENT_REDEPLOYMENT-{target_mine}-{eq_id}"
        description = f"Redeploy equipment '{eq_id}' to mine '{target_mine}' to mitigate production shortfall."
        
        # Prepare action parameters
        params = dict(cand)
        params["equipment_id"] = eq_id
        params["target_mine_id"] = target_mine

        # Pass fleet in context if not already present
        eval_context = dict(context)
        if "equipment_fleet" not in eval_context:
            eval_context["equipment_fleet"] = operational_input.equipment_fleet

        action = CandidateAction(
            action_type=RecommendationType.EQUIPMENT_REDEPLOYMENT.value,
            parameters=params,
        )

        valid, rejected = evaluate_action_candidate(
            candidate_id=candidate_id,
            action=action,
            target_mine_id=target_mine,
            description=description,
            context=eval_context,
            impact=cand.get("impact"),
        )
        if valid:
            valid_recs.append(valid)
        elif rejected:
            rejected_recs.append(rejected)

    return valid_recs, rejected_recs


def evaluate_schedule_rules(
    operational_input: MineOperationalInput,
    context: Dict[str, Any],
) -> tuple[List[Recommendation], List[RejectedRecommendation]]:
    """Generates and evaluates MINE_SCHEDULE_ADJUSTMENT candidate actions."""
    valid_recs: List[Recommendation] = []
    rejected_recs: List[RejectedRecommendation] = []

    candidates: List[Dict[str, Any]] = []
    if "candidate_schedule_adjustments" in context:
        candidates = list(context["candidate_schedule_adjustments"])
    else:
        for sch in operational_input.schedules:
            candidates.append({
                "shift_id": sch.shift_id,
                "target_mine_id": operational_input.mine_id,
                "adjustment_type": "EXTEND_OR_ADD_CREW",
            })

    candidates.sort(key=lambda x: str(x.get("shift_id", "")))

    for cand in candidates:
        shift_id = cand.get("shift_id")
        if not shift_id:
            continue
        
        target_mine = cand.get("target_mine_id", operational_input.mine_id)
        candidate_id = f"CAND-MINE_SCHEDULE_ADJUSTMENT-{target_mine}-{shift_id}"
        description = f"Adjust operational schedule for shift '{shift_id}' at mine '{target_mine}'."

        eval_context = dict(context)
        if "shift_schedules" not in eval_context and operational_input.schedules:
            eval_context["shift_schedules"] = operational_input.schedules

        action = CandidateAction(
            action_type=RecommendationType.MINE_SCHEDULE_ADJUSTMENT.value,
            parameters=dict(cand),
        )

        valid, rejected = evaluate_action_candidate(
            candidate_id=candidate_id,
            action=action,
            target_mine_id=target_mine,
            description=description,
            context=eval_context,
            impact=cand.get("impact"),
        )
        if valid:
            valid_recs.append(valid)
        elif rejected:
            rejected_recs.append(rejected)

    return valid_recs, rejected_recs


def evaluate_blasting_rules(
    operational_input: MineOperationalInput,
    context: Dict[str, Any],
) -> tuple[List[Recommendation], List[RejectedRecommendation]]:
    """Generates and evaluates BLASTING_RESCHEDULING candidate actions."""
    valid_recs: List[Recommendation] = []
    rejected_recs: List[RejectedRecommendation] = []

    candidates: List[Dict[str, Any]] = []
    if "candidate_blasting_reschedules" in context:
        candidates = list(context["candidate_blasting_reschedules"])
    else:
        for b in operational_input.blasting_schedules:
            candidates.append({
                "blast_id": b.blast_id,
                "target_mine_id": operational_input.mine_id,
                "proposed_timing_review": "RESCHEDULE_WINDOW",
            })

    candidates.sort(key=lambda x: str(x.get("blast_id", "")))

    for cand in candidates:
        blast_id = cand.get("blast_id")
        if not blast_id:
            continue

        target_mine = cand.get("target_mine_id", operational_input.mine_id)
        candidate_id = f"CAND-BLASTING_RESCHEDULING-{target_mine}-{blast_id}"
        description = f"Review and reschedule planned timing for blast '{blast_id}' at mine '{target_mine}'."

        eval_context = dict(context)
        if "planned_blasts" not in eval_context and operational_input.blasting_schedules:
            eval_context["planned_blasts"] = [b.blast_id for b in operational_input.blasting_schedules]

        action = CandidateAction(
            action_type=RecommendationType.BLASTING_RESCHEDULING.value,
            parameters=dict(cand),
        )

        valid, rejected = evaluate_action_candidate(
            candidate_id=candidate_id,
            action=action,
            target_mine_id=target_mine,
            description=description,
            context=eval_context,
            impact=cand.get("impact"),
        )
        if valid:
            valid_recs.append(valid)
        elif rejected:
            rejected_recs.append(rejected)

    return valid_recs, rejected_recs


def evaluate_reallocation_rules(
    operational_input: MineOperationalInput,
    context: Dict[str, Any],
) -> tuple[List[Recommendation], List[RejectedRecommendation]]:
    """Generates and evaluates PRODUCTION_REALLOCATION candidate actions."""
    valid_recs: List[Recommendation] = []
    rejected_recs: List[RejectedRecommendation] = []

    candidates: List[Dict[str, Any]] = []
    if "candidate_reallocations" in context:
        candidates = list(context["candidate_reallocations"])

    candidates.sort(key=lambda x: str(x.get("source_mine_id", "")))

    for cand in candidates:
        src_mine = cand.get("source_mine_id", "UNKNOWN_SRC")
        target_mine = cand.get("target_mine_id", operational_input.mine_id)
        allocation_amount = cand.get("allocation_amount", 0)
        
        candidate_id = f"CAND-PRODUCTION_REALLOCATION-{target_mine}-{src_mine}"
        description = f"Reallocate {allocation_amount} MT production target from mine '{src_mine}' to mine '{target_mine}'."

        action = CandidateAction(
            action_type=RecommendationType.PRODUCTION_REALLOCATION.value,
            parameters=dict(cand),
        )

        valid, rejected = evaluate_action_candidate(
            candidate_id=candidate_id,
            action=action,
            target_mine_id=target_mine,
            description=description,
            context=context,
            impact=cand.get("impact"),
        )
        if valid:
            valid_recs.append(valid)
        elif rejected:
            rejected_recs.append(rejected)

    return valid_recs, rejected_recs


def generate_recommendations(
    operational_input: MineOperationalInput,
    context: Optional[Dict[str, Any]] = None,
) -> RuleEngineResult:
    """
    Main entry point for generating candidate recommendations across the 4 action types.
    Strictly filters actions through hard constraints and records soft constraint impacts.
    Deterministic: identical inputs and context always yield identical outputs.
    """
    ctx = dict(context or {})

    # Only generate recommendations if relevant conditions warrant action
    if not is_shortfall_condition_present(operational_input, ctx):
        return RuleEngineResult(valid_recommendations=[], rejected_recommendations=[])

    all_valid: List[Recommendation] = []
    all_rejected: List[RejectedRecommendation] = []

    # 1. Equipment Redeployment
    eq_valid, eq_rejected = evaluate_equipment_rules(operational_input, ctx)
    all_valid.extend(eq_valid)
    all_rejected.extend(eq_rejected)

    # 2. Mine Schedule Adjustment
    sch_valid, sch_rejected = evaluate_schedule_rules(operational_input, ctx)
    all_valid.extend(sch_valid)
    all_rejected.extend(sch_rejected)

    # 3. Blasting Rescheduling
    blst_valid, blst_rejected = evaluate_blasting_rules(operational_input, ctx)
    all_valid.extend(blst_valid)
    all_rejected.extend(blst_rejected)

    # 4. Production Reallocation
    prod_valid, prod_rejected = evaluate_reallocation_rules(operational_input, ctx)
    all_valid.extend(prod_valid)
    all_rejected.extend(prod_rejected)

    return RuleEngineResult(
        valid_recommendations=all_valid,
        rejected_recommendations=all_rejected,
    )


def evaluate_rules(
    operational_input: MineOperationalInput,
    context: Optional[Dict[str, Any]] = None,
) -> RuleEngineResult:
    """Alias for generate_recommendations matching starter interface."""
    return generate_recommendations(operational_input, context)
