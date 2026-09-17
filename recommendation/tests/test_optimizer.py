import pytest
from src.models import (
    Recommendation, RecommendationType, ExpectedImpact, ImpactEstimateResult,
    DataSource, OptimizationConfig
)
from src.optimizer import run_optimization

def create_mock_rec(rec_id, prod_inc=None):
    impact = ExpectedImpact()
    if prod_inc is not None:
        impact.estimated_production_increase = ImpactEstimateResult(
            metric="Production Increase", value=prod_inc, unit="MT",
            data_source=DataSource.SIMULATED, calculation_method="test", available=True
        )
    return Recommendation(
        recommendation_id=rec_id,
        rec_type=RecommendationType.EQUIPMENT_REDEPLOYMENT,
        description="test",
        target_mine_id="Mine-A",
        impact=impact
    )

def test_highest_value_selected():
    rec1 = create_mock_rec("REC-1", prod_inc=100)
    rec2 = create_mock_rec("REC-2", prod_inc=300)
    
    # Conflict between REC-1 and REC-2, should pick REC-2
    config = OptimizationConfig(conflict_rules=[["REC-1", "REC-2"]])
    result = run_optimization([rec1, rec2], config=config)
    
    assert result.optimization_status == "OPTIMAL"
    assert len(result.selected_recommendations) == 1
    assert result.selected_recommendations[0].recommendation_id == "REC-2"
    assert result.objective_value == 300.0
    assert result.conflicts_detected == 2 # 2 vars in the conflict constraint

def test_multiple_compatible_selected():
    rec1 = create_mock_rec("REC-1", prod_inc=100)
    rec2 = create_mock_rec("REC-2", prod_inc=200)
    
    # No conflicts
    result = run_optimization([rec1, rec2])
    
    assert result.optimization_status == "OPTIMAL"
    assert len(result.selected_recommendations) == 2
    assert result.objective_value == 300.0

def test_resource_limits():
    rec1 = create_mock_rec("REC-1", prod_inc=200) # highly efficient
    rec2 = create_mock_rec("REC-2", prod_inc=100) 
    
    # Simulate a resource constraint: budget = 10
    config = OptimizationConfig(resource_limits={"budget": 10.0})
    context = {"simulated_resource_usage": {"REC-1": {"budget": 15.0}, "REC-2": {"budget": 5.0}}}
    
    result = run_optimization([rec1, rec2], config=config, context=context)
    
    assert result.optimization_status == "OPTIMAL"
    assert len(result.selected_recommendations) == 1
    assert result.selected_recommendations[0].recommendation_id == "REC-2" # REC-1 violates budget

def test_unavailable_production_impact():
    rec1 = create_mock_rec("REC-1") # Missing data
    rec2 = create_mock_rec("REC-2", prod_inc=100)
    
    result = run_optimization([rec1, rec2])
    
    assert result.optimization_status == "OPTIMAL"
    assert len(result.selected_recommendations) == 1
    assert result.selected_recommendations[0].recommendation_id == "REC-2"
    assert len(result.rejected_or_unselected_recommendations) == 1
    assert result.rejected_or_unselected_recommendations[0].recommendation_id == "REC-1"
    
def test_empty_candidates():
    result = run_optimization([])
    assert result.optimization_status == "NO_OPTIMIZABLE_CANDIDATES"

def test_all_infeasible():
    rec1 = create_mock_rec("REC-1", prod_inc=100)
    config = OptimizationConfig(resource_limits={"budget": 5.0})
    context = {"simulated_resource_usage": {"REC-1": {"budget": 10.0}}}
    
    result = run_optimization([rec1], config=config, context=context)
    assert result.optimization_status == "OPTIMAL" # OR-Tools treats selecting nothing as optimal if it's the only feasible state with obj=0!
    assert len(result.selected_recommendations) == 0
    assert result.objective_value == 0.0
