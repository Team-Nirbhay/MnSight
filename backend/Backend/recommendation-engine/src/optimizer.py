"""
Module: optimizer
Responsibility: Solve the recommendation selection problem using OR-Tools to maximize an objective
subject to resource limits and conflicts, without inventing data.
"""

from typing import List, Dict, Any, Tuple
from ortools.linear_solver import pywraplp

from src.models import (
    Recommendation,
    OptimizationConfig,
    OptimizationResult
)

def _get_production_gain(rec: Recommendation) -> float:
    """Returns the production gain if available, otherwise None."""
    if (rec.impact.estimated_production_increase and 
        rec.impact.estimated_production_increase.available and
        rec.impact.estimated_production_increase.value is not None):
        return rec.impact.estimated_production_increase.value
    return None

def _get_resource_usage(rec: Recommendation, resource_type: str, context: Dict[str, Any]) -> float:
    """Returns resource usage if explicitly supplied in context."""
    usage_data = context.get("simulated_resource_usage", {})
    if rec.recommendation_id in usage_data and resource_type in usage_data[rec.recommendation_id]:
        return usage_data[rec.recommendation_id][resource_type]
    return 0.0

def run_optimization(
    candidates: List[Recommendation],
    config: OptimizationConfig = None,
    context: Dict[str, Any] = None
) -> OptimizationResult:
    """
    Selects a set of recommendations maximizing the objective function.
    """
    if config is None:
        config = OptimizationConfig()
    if context is None:
        context = {}

    solver = pywraplp.Solver.CreateSolver('SCIP')
    if not solver:
        return OptimizationResult(
            optimization_status="SOLVER_INIT_FAILED",
            selected_recommendations=[],
            rejected_or_unselected_recommendations=candidates,
            objective_value=None,
            constraints_checked=0,
            conflicts_detected=0,
            optimization_explanation="Could not initialize OR-Tools solver SCIP."
        )

    # 1. Decision Variables
    # x[rec.recommendation_id] is 1 if selected, 0 otherwise
    variables: Dict[str, pywraplp.Variable] = {}
    optimizable_candidates = []
    unoptimizable_candidates = []
    
    for rec in candidates:
        # We cannot optimize candidates for a production objective if they lack production data
        # Unless we treat them as 0, but requirements state:
        # "Do NOT treat unavailable production impact as zero production."
        # "Recommendations with unavailable production impact should be marked as not optimizable"
        val = _get_production_gain(rec)
        if config.objective_type == "MAXIMIZE_PRODUCTION" and val is None:
            unoptimizable_candidates.append(rec)
            continue
            
        var = solver.IntVar(0, 1, rec.recommendation_id)
        variables[rec.recommendation_id] = var
        optimizable_candidates.append(rec)

    constraints_added = 0
    conflicts_handled = 0

    # 2. Hard Constraints (Conflicts)
    # A candidate should not be selected if it conflicts with another
    for conflict_group in config.conflict_rules:
        # Sum of x for conflict group <= 1
        expr_vars = [variables[r_id] for r_id in conflict_group if r_id in variables]
        if len(expr_vars) > 1:
            constraint = solver.RowConstraint(0, 1, "")
            for v in expr_vars:
                constraint.SetCoefficient(v, 1)
            constraints_added += 1
            conflicts_handled += len(expr_vars)

    # 3. Resource Limits
    for res_name, res_limit in config.resource_limits.items():
        constraint = solver.RowConstraint(0, res_limit, f"Limit_{res_name}")
        for rec in optimizable_candidates:
            usage = _get_resource_usage(rec, res_name, context)
            if usage > 0:
                constraint.SetCoefficient(variables[rec.recommendation_id], usage)
        constraints_added += 1

    # 4. Objective Function
    objective = solver.Objective()
    objective.SetMaximization()
    
    for rec in optimizable_candidates:
        if config.objective_type == "MAXIMIZE_PRODUCTION":
            val = _get_production_gain(rec)
            if val is not None:
                objective.SetCoefficient(variables[rec.recommendation_id], val)

    # Solve
    if not optimizable_candidates:
        # Nothing to optimize
        return OptimizationResult(
            optimization_status="NO_OPTIMIZABLE_CANDIDATES",
            selected_recommendations=[],
            rejected_or_unselected_recommendations=candidates,
            objective_value=None,
            constraints_checked=constraints_added,
            conflicts_detected=conflicts_handled,
            optimization_explanation="None of the candidates provided calculable metrics for the objective."
        )

    status = solver.Solve()

    selected = []
    unselected = list(unoptimizable_candidates) # Start with those we skipped
    obj_val = None

    if status == pywraplp.Solver.OPTIMAL or status == pywraplp.Solver.FEASIBLE:
        obj_val = objective.Value()
        status_str = "OPTIMAL" if status == pywraplp.Solver.OPTIMAL else "FEASIBLE"
        
        for rec in optimizable_candidates:
            if variables[rec.recommendation_id].solution_value() > 0.5:
                selected.append(rec)
            else:
                unselected.append(rec)
                
        explanation = (
            f"Solver returned {status_str} with objective {obj_val:.2f}. "
            f"Selected {len(selected)} out of {len(optimizable_candidates)} optimizable recommendations. "
            f"{len(unoptimizable_candidates)} recommendations were excluded due to missing data for objective."
        )
    else:
        status_str = "INFEASIBLE"
        unselected.extend(optimizable_candidates)
        explanation = "Solver failed to find a feasible solution under the given conflicts and limits."

    # Tie-breaking determinism is naturally handled by OR-Tools which behaves deterministically for identical inputs.
    return OptimizationResult(
        optimization_status=status_str,
        selected_recommendations=selected,
        rejected_or_unselected_recommendations=unselected,
        objective_value=obj_val,
        constraints_checked=constraints_added,
        conflicts_detected=conflicts_handled,
        optimization_explanation=explanation
    )
