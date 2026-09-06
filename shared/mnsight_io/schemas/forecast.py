from datetime import date
from pydantic import BaseModel, ConfigDict, Field, field_validator
from .common import ContractBase

class ForecastPoint(BaseModel):
    model_config = ConfigDict(extra="forbid")
    date: date
    predicted_production: float = Field(ge=0)

class ProductionForecastResult(ContractBase):
    mine_id: str = Field(min_length=1)
    horizon_days: int = Field(ge=1)
    forecast: list[ForecastPoint] = Field(min_length=1)
    model_version: str = Field(min_length=1)

    @field_validator("horizon_days")
    @classmethod
    def validate_horizon(cls, value: int) -> int:
        if value not in {7, 30, 90}:
            raise ValueError("horizon_days must be one of 7, 30, or 90")
        return value
