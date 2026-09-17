"""
Module: ranking
Responsibility: Rank valid recommendations based on explicit data without inventing numbers.
"""

from typing import List, Dict, Any, Tuple
from src.models import (
    Recommendation,
    RankingWeights,
    RankedRecommendation,
    ConstraintType
)

def calculate_score(
    rec: Recommendation,
    weights: RankingWeights,
    context: Dict[str, Any]
) -> Tuple[float, Dict[str, float], List[str], str]:
    
    score = 0.0
    components = {}
    unavailable = []
    explanations = []

    # 1. Production Gain
    if rec.impact.estimated_production_increase and rec.impact.estimated_production_increase.available:
        val = rec.impact.estimated_production_increase.value
        if val is not None:
            comp_score = val * weights.production_gain
            components["production_gain"] = comp_score
            score += comp_score
            explanations.append(f"Production Gain: +{comp_score:.2f} ({val} MT)")
        else:
            unavailable.append("production_gain")
    else:
        unavailable.append("production_gain")

    # 2. Risk Reduction
    # We only use explicit simulated/verified risk reduction values from context
    risk_reduction_data = context.get("simulated_risk_reductions", {})
    if rec.recommendation_id in risk_reduction_data:
        val = risk_reduction_data[rec.recommendation_id]
        comp_score = val * weights.risk_reduction
        components["risk_reduction"] = comp_score
        score += comp_score
        explanations.append(f"Risk Reduction: +{comp_score:.2f} (from explicit data)")
    else:
        unavailable.append("risk_reduction")

    # 3. Resource Availability
    resource_avail_data = context.get("simulated_resource_availability", {})
    if rec.recommendation_id in resource_avail_data:
        val = resource_avail_data[rec.recommendation_id]
        comp_score = val * weights.resource_availability
        components["resource_availability"] = comp_score
        score += comp_score
        explanations.append(f"Resource Availability: +{comp_score:.2f} (from explicit data)")
    else:
        unavailable.append("resource_availability")
        
    # 4. Implementation Cost
    if rec.impact.estimated_cost_impact and rec.impact.estimated_cost_impact.available:
        val = rec.impact.estimated_cost_impact.value
        if val is not None:
            comp_score = val * weights.implementation_cost
            components["implementation_cost"] = comp_score
            score += comp_score
            explanations.append(f"Cost Penalty: {comp_score:.2f} ({val} USD)")
        else:
            unavailable.append("implementation_cost")
    else:
        unavailable.append("implementation_cost")
        
    # 5. Soft Constraint Penalty
    soft_penalties = 0.0
    soft_violations = 0
    for cr in rec.constraint_evaluation_results:
        if cr.constraint_type == ConstraintType.SOFT and not cr.passed:
            soft_violations += 1
            
    if soft_violations > 0:
        comp_score = soft_violations * weights.soft_constraint_penalty
        components["soft_constraint_penalty"] = comp_score
        score += comp_score
        explanations.append(f"Soft Constraints: {comp_score:.2f} ({soft_violations} violations)")
        
    # Formatting explanation
    if not explanations:
        explanation_str = "No calculable metrics available. Ranked neutrally."
    else:
        explanation_str = "Score derived from: " + ", ".join(explanations)
        
    if unavailable:
        explanation_str += f". [Missing data for: {', '.join(unavailable)}]"
        
    return score, components, unavailable, explanation_str


def rank_recommendations(
    recommendations: List[Recommendation],
    weights: RankingWeights = None,
    context: Dict[str, Any] = None
) -> List[RankedRecommendation]:
    """
    Ranks a list of valid recommendations based on explicit data.
    """
    if weights is None:
        weights = RankingWeights() # Defaults are PROJECT/DEMO PARAMETERS
        
    if context is None:
        context = {}
        
    ranked_list = []
    
    # Calculate score for each recommendation
    scored_items = []
    for rec in recommendations:
        score, components, unavailable, explanation = calculate_score(rec, weights, context)
        scored_items.append((score, rec, components, unavailable, explanation))
        
    # Sort descending by score. We use recommendation_id as a secondary sort key to guarantee deterministic ties.
    scored_items.sort(key=lambda x: (x[0], x[1].recommendation_id), reverse=True)
    
    # Create RankedRecommendation objects
    for i, (score, rec, components, unavailable, explanation) in enumerate(scored_items):
        ranked_list.append(
            RankedRecommendation(
                recommendation=rec,
                rank=i + 1,
                ranking_score=score,
                score_components=components,
                unavailable_components=unavailable,
                ranking_explanation=explanation
            )
        )
        
    return ranked_list
