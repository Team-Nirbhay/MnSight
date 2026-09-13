from pydantic import BaseModel, Field, model_validator
from typing import Dict, Any, Optional
from src.models import MineOperationalInput, RankingWeights, OptimizationConfig

class RecommendationRequest(BaseModel):
    mine_id: Optional[str] = Field(
        None,
        description="The ID of the mine to fetch data from the database."
    )
    operational_input: Optional[MineOperationalInput] = Field(
        None, 
        description="The validated operational data for the mine. Overrides database fetch if provided."
    )
    context: Dict[str, Any] = Field(
        default_factory=dict, 
        description="Temporary MVP infrastructure for context. Not automatically verified."
    )
    ranking_weights: Optional[RankingWeights] = Field(
        None, 
        description="Optional overriding weights for the ranking algorithm."
    )
    optimization_config: Optional[OptimizationConfig] = Field(
        None, 
        description="Optional configuration for the solver."
    )

    @model_validator(mode='before')
    @classmethod
    def check_input_provided(cls, data: Any) -> Any:
        if isinstance(data, dict):
            mine_id = data.get('mine_id')
            op_input = data.get('operational_input')
            if not mine_id and not op_input:
                raise ValueError('Either mine_id or operational_input must be provided')
        return data
