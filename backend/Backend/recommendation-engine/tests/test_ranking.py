import pytest
from src.models import (
    Recommendation, RecommendationType, ExpectedImpact, ImpactEstimateResult,
    DataSource, RankingWeights, ConstraintResult, ConstraintType
)
from src.ranking import rank_recommendations

def create_mock_rec(rec_id, prod_inc=None, cost=None, soft_fails=0):
    impact = ExpectedImpact()
    if prod_inc is not None:
        impact.estimated_production_increase = ImpactEstimateResult(
            metric="Production Increase", value=prod_inc, unit="MT",
            data_source=DataSource.SIMULATED, calculation_method="test", available=True
        )
    if cost is not None:
        impact.estimated_cost_impact = ImpactEstimateResult(
            metric="Cost Impact", value=cost, unit="USD",
            data_source=DataSource.SIMULATED, calculation_method="test", available=True
        )
        
    constraints = []
    for i in range(soft_fails):
        constraints.append(ConstraintResult(
            constraint_id=f"SOFT-0{i}", constraint_type=ConstraintType.SOFT, passed=False, reason="test"
        ))
        
    return Recommendation(
        recommendation_id=rec_id,
        rec_type=RecommendationType.EQUIPMENT_REDEPLOYMENT,
        description="test",
        target_mine_id="Mine-A",
        impact=impact,
        constraint_evaluation_results=constraints
    )

def test_ranking_empty_list():
    assert rank_recommendations([]) == []

def test_ranking_deterministic_ties():
    rec1 = create_mock_rec("REC-B")
    rec2 = create_mock_rec("REC-A")
    
    ranked = rank_recommendations([rec1, rec2])
    assert len(ranked) == 2
    # REC-B and REC-A tie with score 0. Tie-breaker is recommendation_id descending.
    # REC-B > REC-A as string, so REC-B should be ranked first due to reverse=True.
    assert ranked[0].recommendation.recommendation_id == "REC-B"
    assert ranked[1].recommendation.recommendation_id == "REC-A"

def test_production_gain_impact():
    rec1 = create_mock_rec("REC-1", prod_inc=100)
    rec2 = create_mock_rec("REC-2", prod_inc=200)
    
    ranked = rank_recommendations([rec1, rec2])
    assert ranked[0].recommendation.recommendation_id == "REC-2"
    assert ranked[0].ranking_score == 200.0
    assert ranked[1].recommendation.recommendation_id == "REC-1"

def test_risk_reduction_impact():
    rec1 = create_mock_rec("REC-1")
    rec2 = create_mock_rec("REC-2")
    
    context = {"simulated_risk_reductions": {"REC-2": 50}}
    ranked = rank_recommendations([rec1, rec2], context=context)
    
    assert ranked[0].recommendation.recommendation_id == "REC-2"
    assert ranked[0].ranking_score == 50.0

def test_resource_availability_impact():
    rec1 = create_mock_rec("REC-1")
    rec2 = create_mock_rec("REC-2")
    
    context = {"simulated_resource_availability": {"REC-1": 10}}
    ranked = rank_recommendations([rec1, rec2], context=context)
    
    assert ranked[0].recommendation.recommendation_id == "REC-1"
    assert ranked[0].ranking_score == 10.0

def test_soft_constraint_penalty():
    rec1 = create_mock_rec("REC-1", prod_inc=100)
    rec2 = create_mock_rec("REC-2", prod_inc=100, soft_fails=2)
    
    ranked = rank_recommendations([rec1, rec2])
    # rec1 score = 100
    # rec2 score = 100 - 2*1 = 98
    assert ranked[0].recommendation.recommendation_id == "REC-1"
    assert ranked[1].recommendation.recommendation_id == "REC-2"
    assert ranked[1].ranking_score == 98.0

def test_missing_metrics():
    rec1 = create_mock_rec("REC-1")
    ranked = rank_recommendations([rec1])
    
    res = ranked[0]
    assert "production_gain" in res.unavailable_components
    assert "risk_reduction" in res.unavailable_components
    assert "resource_availability" in res.unavailable_components
    assert "implementation_cost" in res.unavailable_components
    assert res.ranking_score == 0.0

def test_ranking_explanation_generated():
    rec1 = create_mock_rec("REC-1", prod_inc=100, cost=50, soft_fails=1)
    context = {"simulated_risk_reductions": {"REC-1": 10}}
    ranked = rank_recommendations([rec1], context=context)
    
    explanation = ranked[0].ranking_explanation
    assert "Production Gain:" in explanation
    assert "Risk Reduction:" in explanation
    assert "Cost Penalty:" in explanation
    assert "Soft Constraints:" in explanation
    assert "Missing data for: resource_availability" in explanation
