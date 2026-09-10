from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict
from enum import Enum
from datetime import datetime, date

# -------------------------------------------------------------------
# Core Enums
# -------------------------------------------------------------------
class RecommendationType(str, Enum):
    EQUIPMENT_REDEPLOYMENT = "EQUIPMENT_REDEPLOYMENT"
    MINE_SCHEDULE_ADJUSTMENT = "MINE_SCHEDULE_ADJUSTMENT"
    BLASTING_RESCHEDULING = "BLASTING_RESCHEDULING"
    PRODUCTION_REALLOCATION = "PRODUCTION_REALLOCATION"

class DataSource(str, Enum):
    VERIFIED_INPUT = "VERIFIED_INPUT"
    MODEL_DERIVED = "MODEL_DERIVED"
    SIMULATED = "SIMULATED"

class ConstraintType(str, Enum):
    HARD = "HARD"
    SOFT = "SOFT"

class ConstraintResult(BaseModel):
    constraint_id: str = Field(..., description="Unique identifier for the constraint")
    constraint_type: ConstraintType = Field(..., description="HARD (mandatory) or SOFT (trade-off/penalty)")
    passed: bool = Field(..., description="True if satisfied, False if violated or required data missing")
    reason: str = Field(..., description="Detailed explanation of the pass/fail determination")

# -------------------------------------------------------------------
# Input Data (Verified or Model-Derived)
# -------------------------------------------------------------------
class EquipmentAvailability(BaseModel):
    equipment_id: str = Field(..., description="Unique identifier for the equipment")
    equipment_type: str = Field(..., description="Type of the equipment (e.g., excavator, dumper)")
    status: str = Field(..., description="Current operational status (e.g., active, maintenance, idle)")
    available_hours: float = Field(..., ge=0, le=24, description="Number of available hours per day")
    current_location: Optional[str] = Field(None, description="Current location/mine ID of the equipment")
    data_source: DataSource = Field(DataSource.VERIFIED_INPUT, description="Source of this data")

class ProductionForecast(BaseModel):
    forecast_date: date = Field(..., description="Date of the forecast")
    predicted_tonnage: float = Field(..., ge=0, description="Predicted production in metric tons")
    lower_bound_tonnage: Optional[float] = Field(None, ge=0, description="Lower bound of the forecast (e.g., P10/P90)")
    upper_bound_tonnage: Optional[float] = Field(None, ge=0, description="Upper bound of the forecast (e.g., P10/P90)")
    data_source: DataSource = Field(DataSource.MODEL_DERIVED, description="Forecasts are inherently model-derived")

class ProductionTarget(BaseModel):
    target_date: date = Field(..., description="Target date for the production")
    target_tonnage: float = Field(..., ge=0, description="Target production in metric tons")
    priority: int = Field(1, ge=1, le=5, description="Priority level of the target (1-5)")
    data_source: DataSource = Field(DataSource.VERIFIED_INPUT, description="Targets are typically verified input from management")

class ShortfallRisk(BaseModel):
    risk_level: str = Field(..., description="Risk level classification (e.g., low, medium, high)")
    expected_shortfall: float = Field(..., ge=0, description="Expected shortfall amount in metric tons")
    probability: float = Field(..., ge=0, le=1, description="Probability of shortfall occurring (0.0 to 1.0)")
    data_source: DataSource = Field(DataSource.MODEL_DERIVED, description="Risk assessments are model-derived")

class MineScheduleInformation(BaseModel):
    shift_id: str = Field(..., description="Identifier for the shift")
    shift_date: date = Field(..., description="Date of the shift")
    start_time: datetime = Field(..., description="Shift start time")
    end_time: datetime = Field(..., description="Shift end time")
    assigned_workers: int = Field(..., ge=0, description="Number of workers assigned to the shift")
    data_source: DataSource = Field(DataSource.VERIFIED_INPUT, description="Schedules are verified input")

class BlastingScheduleInformation(BaseModel):
    blast_id: str = Field(..., description="Identifier for the blasting event")
    scheduled_time: datetime = Field(..., description="Scheduled time for the blast")
    location: str = Field(..., description="Location of the blasting within the mine")
    estimated_yield: Optional[float] = Field(None, ge=0, description="Estimated yield in metric tons (model-derived if present)")
    data_source: DataSource = Field(DataSource.VERIFIED_INPUT, description="Schedule is verified input, yield estimate is optional")

class ConstraintDefinition(BaseModel):
    constraint_id: str = Field(..., description="Unique ID for the constraint")
    is_hard_constraint: bool = Field(..., description="True if mandatory (cannot be violated), False if it is a soft constraint that can be penalized")
    description: str = Field(..., description="Description of the constraint logic (No MOIL specific thresholds hardcoded yet)")

class MineOperationalInput(BaseModel):
    mine_id: str = Field(..., description="Unique identifier for the mine")
    current_forecast: ProductionForecast
    target: ProductionTarget
    shortfall_risk: ShortfallRisk
    equipment_fleet: List[EquipmentAvailability] = Field(default_factory=list)
    schedules: List[MineScheduleInformation] = Field(default_factory=list)
    blasting_schedules: List[BlastingScheduleInformation] = Field(default_factory=list)
    constraints: List[ConstraintDefinition] = Field(default_factory=list, description="List of hard and soft constraints to apply")

# -------------------------------------------------------------------
# Recommendation Engine Outputs
# -------------------------------------------------------------------
class ImpactEstimateResult(BaseModel):
    metric: str = Field(..., description="Name of the estimated metric")
    value: Optional[float] = Field(None, description="Calculated value, or None if uncalculable")
    unit: str = Field(..., description="Unit of measurement")
    data_source: DataSource = Field(..., description="Source of the data used for estimation")
    calculation_method: str = Field(..., description="Description of how the value was calculated")
    available: bool = Field(..., description="True if a value was successfully calculated, False otherwise")

class ExpectedImpact(BaseModel):
    estimated_production_increase: Optional[ImpactEstimateResult] = Field(None, description="Engine-derived estimate of production increase. Unavailable if cannot be derived from verified data.")
    estimated_cost_impact: Optional[ImpactEstimateResult] = Field(None, description="Optional model/project estimate of implementation cost. Distinct from actual verified data.")
    estimated_time_to_implement_hours: Optional[ImpactEstimateResult] = Field(None, description="Engine-derived estimate of time to implement in hours. Unavailable if cannot be derived from verified data.")

class Recommendation(BaseModel):
    recommendation_id: str = Field(..., description="Unique identifier for this recommendation")
    rec_type: RecommendationType
    description: str = Field(..., description="Detailed description of the recommended action")
    target_mine_id: str = Field(..., description="Mine ID where the recommendation applies")
    impact: ExpectedImpact = Field(default_factory=ExpectedImpact, description="Expected impact if this recommendation is applied")
    model_confidence_score: Optional[float] = Field(None, ge=0, le=1, description="Optional confidence score, useful if recommendations rely on probabilistic models. Omitted for deterministic rules.")
    constraint_evaluation_results: List[ConstraintResult] = Field(default_factory=list, description="Constraint evaluation records for this recommendation")

class RejectedRecommendation(BaseModel):
    candidate_id: str = Field(..., description="Identifier for the rejected candidate recommendation")
    rec_type: RecommendationType = Field(..., description="Type of recommendation that was rejected")
    description: str = Field(..., description="Description of the candidate action")
    target_mine_id: str = Field(..., description="Target mine ID")
    failed_constraints: List[ConstraintResult] = Field(..., description="List of failed hard constraints that caused rejection")
    rejection_reason: str = Field(..., description="Detailed reason for rejection")

class RuleEngineResult(BaseModel):
    valid_recommendations: List[Recommendation] = Field(default_factory=list, description="Candidate recommendations that passed all hard constraints")
    rejected_recommendations: List[RejectedRecommendation] = Field(default_factory=list, description="Candidate recommendations rejected due to hard constraint violations")

class RankingWeights(BaseModel):
    production_gain: float = Field(1.0, description="PROJECT/DEMO PARAMETER: Weight for production gain. Neutral default.")
    risk_reduction: float = Field(1.0, description="PROJECT/DEMO PARAMETER: Weight for risk reduction. Neutral default.")
    resource_availability: float = Field(1.0, description="PROJECT/DEMO PARAMETER: Weight for resource availability. Neutral default.")
    implementation_cost: float = Field(-1.0, description="PROJECT/DEMO PARAMETER: Weight for implementation cost (negative). Neutral default.")
    soft_constraint_penalty: float = Field(-1.0, description="PROJECT/DEMO PARAMETER: Weight for soft constraint penalties (negative). Neutral default.")

class RankedRecommendation(BaseModel):
    recommendation: Recommendation
    rank: int = Field(..., description="Rank of the recommendation (1 is highest)")
    ranking_score: float = Field(..., description="Total calculable score")
    score_components: Dict[str, float] = Field(..., description="Breakdown of score components based on available data")
    unavailable_components: List[str] = Field(..., description="List of components that could not be scored due to missing data")
    ranking_explanation: str = Field(..., description="Explanation of why this recommendation received its rank")

class EngineStatus(str, Enum):
    SUCCESS = "SUCCESS"
    PARTIAL_DATA = "PARTIAL_DATA"
    NO_VALID_RECOMMENDATIONS = "NO_VALID_RECOMMENDATIONS"
    OPTIMIZATION_INFEASIBLE = "OPTIMIZATION_INFEASIBLE"

class EngineResponse(BaseModel):
    response_id: str = Field(..., description="Unique identifier for the response")
    timestamp: datetime = Field(..., description="Time the response was generated")
    engine_status: EngineStatus = Field(..., description="Overall status of the engine execution")
    selected_recommendations: List[RankedRecommendation] = Field(..., description="Optimizable, valid, and selected by solver")
    ranked_but_not_selected: List[RankedRecommendation] = Field(..., description="Optimizable, valid, but not selected due to limits/conflicts")
    unoptimizable_recommendations: List[RankedRecommendation] = Field(..., description="Valid but missing data for optimization objective")
    infeasible_recommendations: List[RejectedRecommendation] = Field(..., description="Rejected due to hard constraint violations")
    optimization_explanation: str = Field(..., description="Details from the solver")
    
class OptimizationConfig(BaseModel):
    objective_type: str = Field("MAXIMIZE_PRODUCTION", description="PROJECT/DEMO PARAMETER: Objective for the solver.")
    resource_limits: Dict[str, float] = Field(default_factory=dict, description="PROJECT/DEMO PARAMETER: Explicit resource limits.")
    conflict_rules: List[List[str]] = Field(default_factory=list, description="PROJECT/DEMO PARAMETER: Groups of mutually exclusive recommendation IDs.")
    optional_weights: Dict[str, float] = Field(default_factory=dict, description="PROJECT/DEMO PARAMETER: Optional weights for multi-objective functions.")

class OptimizationResult(BaseModel):
    optimization_status: str = Field(..., description="Status string from OR-Tools solver")
    selected_recommendations: List[Recommendation] = Field(..., description="Recommendations chosen by the optimizer")
    rejected_or_unselected_recommendations: List[Recommendation] = Field(..., description="Valid recommendations that were not selected due to conflicts or sub-optimality")
    objective_value: Optional[float] = Field(None, description="Calculated objective value, if available")
    constraints_checked: int = Field(..., description="Number of solver constraints added")
    conflicts_detected: int = Field(..., description="Number of conflicts actively prevented")
    optimization_explanation: str = Field(..., description="Human readable explanation of the solver's decisions")
