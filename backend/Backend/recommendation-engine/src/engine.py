"""
Module: engine
Responsibility: End-to-end orchestration of validation, rules, impact, ranking, and optimization.
"""
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional

from src.models import (
    MineOperationalInput,
    OptimizationConfig,
    RankingWeights,
    EngineResponse,
    EngineStatus,
    RankedRecommendation,
    RejectedRecommendation,
    Recommendation
)
from src.rules import generate_recommendations
from src.impact import attach_impacts
from src.ranking import rank_recommendations
from src.optimizer import run_optimization, _get_production_gain

def run_engine(
    operational_input: MineOperationalInput,
    context: Optional[Dict[str, Any]] = None,
    ranking_weights: Optional[RankingWeights] = None,
    optimization_config: Optional[OptimizationConfig] = None
) -> EngineResponse:
    """
    Executes the full end-to-end recommendation engine pipeline.
    """
    ctx = context or {}
    opt_config = optimization_config or OptimizationConfig()
    
    # 1. Rule Engine (Candidate generation & Hard/Soft Constraint Evaluation)
    rule_result = generate_recommendations(operational_input, ctx)
    infeasible = rule_result.rejected_recommendations
    valid_candidates = rule_result.valid_recommendations
    
    if not valid_candidates:
        return EngineResponse(
            response_id=f"RESP-{uuid.uuid4()}",
            timestamp=datetime.now(timezone.utc),
            engine_status=EngineStatus.NO_VALID_RECOMMENDATIONS,
            selected_recommendations=[],
            ranked_but_not_selected=[],
            unoptimizable_recommendations=[],
            infeasible_recommendations=infeasible,
            optimization_explanation="No valid recommendations generated to optimize."
        )

    # 2. Impact Estimation
    impacted_candidates = attach_impacts(valid_candidates, ctx)
    
    # 3. Ranking
    ranked_candidates = rank_recommendations(impacted_candidates, ranking_weights, ctx)
    
    # We must distinguish between OPTIMIZABLE and NOT_OPTIMIZABLE before sending to the optimizer.
    # The optimizer currently looks at the 'candidates' and internally decides what is unoptimizable.
    # We will pass all valid recommendations to the optimizer.
    
    # To use optimizer, we need to pass List[Recommendation]. We can reconstruct this list from RankedRecommendation
    # but we also want to keep the ranking output.
    rec_to_ranked = {r.recommendation.recommendation_id: r for r in ranked_candidates}
    
    # 4. Optimization
    opt_result = run_optimization(impacted_candidates, opt_config, ctx)
    
    selected_recs = []
    unselected_recs = []
    unoptimizable_recs = []
    
    # We must categorize the unselected/rejected into: unoptimizable vs ranked_but_not_selected
    # The optimizer returns them all in rejected_or_unselected_recommendations
    # A recommendation is unoptimizable if it lacks the data required by the objective.
    
    for rec in opt_result.selected_recommendations:
        selected_recs.append(rec_to_ranked[rec.recommendation_id])
        
    for rec in opt_result.rejected_or_unselected_recommendations:
        # Determine if it was NOT_OPTIMIZABLE or just NOT_SELECTED
        if opt_config.objective_type == "MAXIMIZE_PRODUCTION" and _get_production_gain(rec) is None:
            unoptimizable_recs.append(rec_to_ranked[rec.recommendation_id])
        else:
            unselected_recs.append(rec_to_ranked[rec.recommendation_id])
            
    # Sort the final outputs by rank
    selected_recs.sort(key=lambda x: x.rank)
    unselected_recs.sort(key=lambda x: x.rank)
    unoptimizable_recs.sort(key=lambda x: x.rank)

    # Determine Engine Status
    status = EngineStatus.SUCCESS
    
    if opt_result.optimization_status == "INFEASIBLE":
        status = EngineStatus.OPTIMIZATION_INFEASIBLE
    elif opt_result.optimization_status == "NO_OPTIMIZABLE_CANDIDATES":
        status = EngineStatus.PARTIAL_DATA
    elif len(unoptimizable_recs) > 0:
        status = EngineStatus.PARTIAL_DATA

    return EngineResponse(
        response_id=f"RESP-{uuid.uuid4()}",
        timestamp=datetime.now(timezone.utc),
        engine_status=status,
        selected_recommendations=selected_recs,
        ranked_but_not_selected=unselected_recs,
        unoptimizable_recommendations=unoptimizable_recs,
        infeasible_recommendations=infeasible,
        optimization_explanation=opt_result.optimization_explanation
    )
