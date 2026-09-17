"""
Module: impact
Responsibility: Estimate the operational impact of valid recommendations.
"""
from typing import Dict, Any, Optional

from src.models import (
    Recommendation,
    RecommendationType,
    ExpectedImpact,
    ImpactEstimateResult,
    DataSource
)

def _unavailable_impact(metric: str, unit: str) -> ImpactEstimateResult:
    return ImpactEstimateResult(
        metric=metric,
        value=None,
        unit=unit,
        data_source=DataSource.MODEL_DERIVED,
        calculation_method="Not calculable from available data",
        available=False
    )

def _extract_entity_id(rec: Recommendation) -> str:
    prefix = f"REC-{rec.rec_type.value}-{rec.target_mine_id}-"
    if rec.recommendation_id.startswith(prefix):
        return rec.recommendation_id[len(prefix):]
    return rec.recommendation_id.split("-")[-1] # fallback

def estimate_equipment_redeployment_impact(rec: Recommendation, context: Dict[str, Any]) -> ExpectedImpact:
    eq_id = _extract_entity_id(rec)
    impact = ExpectedImpact()
    
    simulated_transport_times = context.get("simulated_transport_times", {})
    
    if simulated_transport_times and eq_id in simulated_transport_times:
        val = simulated_transport_times[eq_id]
        impact.estimated_time_to_implement_hours = ImpactEstimateResult(
            metric="Time to Implement",
            value=val,
            unit="hours",
            data_source=DataSource.SIMULATED,
            calculation_method="Explicitly supplied simulated transport time",
            available=True
        )
    else:
        impact.estimated_time_to_implement_hours = _unavailable_impact("Time to Implement", "hours")
         
    impact.estimated_production_increase = _unavailable_impact("Production Increase", "MT")
    impact.estimated_cost_impact = _unavailable_impact("Cost Impact", "USD")
    return impact


def estimate_schedule_adjustment_impact(rec: Recommendation, context: Dict[str, Any]) -> ExpectedImpact:
    impact = ExpectedImpact()
    impact.estimated_time_to_implement_hours = _unavailable_impact("Time to Implement", "hours")
    
    simulated_gains = context.get("simulated_schedule_production_gains", {})
    shift_id = _extract_entity_id(rec)
    
    if simulated_gains and shift_id in simulated_gains:
        impact.estimated_production_increase = ImpactEstimateResult(
            metric="Production Increase",
            value=simulated_gains[shift_id],
            unit="MT",
            data_source=DataSource.SIMULATED,
            calculation_method="Explicitly supplied simulated production gain",
            available=True
        )
    else:
        impact.estimated_production_increase = _unavailable_impact("Production Increase", "MT")
        
    impact.estimated_cost_impact = _unavailable_impact("Cost Impact", "USD")
    return impact


def estimate_blasting_rescheduling_impact(rec: Recommendation, context: Dict[str, Any]) -> ExpectedImpact:
    impact = ExpectedImpact()
    
    simulated_timing = context.get("simulated_blasting_reschedule_times", {})
    blast_id = _extract_entity_id(rec)
    
    if simulated_timing and blast_id in simulated_timing:
         impact.estimated_time_to_implement_hours = ImpactEstimateResult(
             metric="Time to Implement",
             value=simulated_timing[blast_id],
             unit="hours",
             data_source=DataSource.SIMULATED,
             calculation_method="Explicitly supplied simulated rescheduling delay",
             available=True
         )
    else:
         impact.estimated_time_to_implement_hours = _unavailable_impact("Time to Implement", "hours")
         
    impact.estimated_production_increase = _unavailable_impact("Production Increase", "MT")
    impact.estimated_cost_impact = _unavailable_impact("Cost Impact", "USD")
    return impact


def estimate_production_reallocation_impact(rec: Recommendation, context: Dict[str, Any]) -> ExpectedImpact:
    impact = ExpectedImpact()
    
    simulated_recovery = context.get("simulated_production_recovery", {})
    src_mine = _extract_entity_id(rec)
    key = f"{src_mine}_to_{rec.target_mine_id}"
    
    if simulated_recovery and key in simulated_recovery:
        impact.estimated_production_increase = ImpactEstimateResult(
            metric="Production Recovery",
            value=simulated_recovery[key],
            unit="MT",
            data_source=DataSource.SIMULATED,
            calculation_method="Explicitly supplied simulated production recovery (not a guaranteed target reallocation)",
            available=True
        )
    else:
        impact.estimated_production_increase = _unavailable_impact("Production Recovery", "MT")

    impact.estimated_time_to_implement_hours = _unavailable_impact("Time to Implement", "hours")
    impact.estimated_cost_impact = _unavailable_impact("Cost Impact", "USD")
    return impact


def estimate_impact(rec: Recommendation, context: Dict[str, Any]) -> ExpectedImpact:
    """
    Estimates the impact of a given recommendation based on its type and available context.
    Delegates to specific estimator functions.
    """
    if rec.rec_type == RecommendationType.EQUIPMENT_REDEPLOYMENT:
        return estimate_equipment_redeployment_impact(rec, context)
    elif rec.rec_type == RecommendationType.MINE_SCHEDULE_ADJUSTMENT:
        return estimate_schedule_adjustment_impact(rec, context)
    elif rec.rec_type == RecommendationType.BLASTING_RESCHEDULING:
        return estimate_blasting_rescheduling_impact(rec, context)
    elif rec.rec_type == RecommendationType.PRODUCTION_REALLOCATION:
        return estimate_production_reallocation_impact(rec, context)
    
    # Fallback
    impact = ExpectedImpact()
    impact.estimated_production_increase = _unavailable_impact("Production Increase", "MT")
    impact.estimated_cost_impact = _unavailable_impact("Cost Impact", "USD")
    impact.estimated_time_to_implement_hours = _unavailable_impact("Time to Implement", "hours")
    return impact

def attach_impacts(recommendations: list[Recommendation], context: Dict[str, Any]) -> list[Recommendation]:
    """Attaches estimated impacts to a list of recommendations."""
    for rec in recommendations:
        rec.impact = estimate_impact(rec, context)
    return recommendations
