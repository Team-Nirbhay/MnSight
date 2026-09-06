from typing import Any
from pydantic import BaseModel, ConfigDict, Field
from .common import ContractBase

class RecommendationScenario(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: str = Field(min_length=1)
    rank: int = Field(ge=1)
    expected_impact: dict[str, Any] = Field(default_factory=dict)
    assumptions: list[str] = Field(default_factory=list)

class RecommendationResult(ContractBase):
    mine_id: str = Field(min_length=1)
    risk_state: str = Field(min_length=1)
    scenarios: list[RecommendationScenario] = Field(min_length=1)
    planner_review_required: bool = True
