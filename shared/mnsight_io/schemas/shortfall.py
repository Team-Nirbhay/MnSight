from enum import Enum
from pydantic import Field, model_validator
from .common import ContractBase

class ShortfallStatus(str, Enum):
    NO_SHORTFALL = "NO_SHORTFALL"
    SHORTFALL = "SHORTFALL"

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class ShortfallResult(ContractBase):
    mine_id: str = Field(min_length=1)
    target: float = Field(ge=0)
    forecast: float = Field(ge=0)
    shortfall: float = Field(ge=0)
    status: ShortfallStatus
    risk_level: RiskLevel | None = None
    shortfall_probability: float | None = Field(default=None, ge=0, le=1)
    drivers: dict[str, float] | None = None

    @model_validator(mode="after")
    def validate_consistency(self):
        expected = max(self.target - self.forecast, 0.0)
        if abs(self.shortfall - expected) > 1e-9:
            raise ValueError(f"shortfall must equal max(target - forecast, 0) = {expected}")
        expected_status = ShortfallStatus.SHORTFALL if expected > 0 else ShortfallStatus.NO_SHORTFALL
        if self.status != expected_status:
            raise ValueError(f"status must be {expected_status.value} for the supplied target/forecast")
        return self
