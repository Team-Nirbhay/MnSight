from enum import Enum
from pydantic import Field, field_validator
from .common import ContractBase

class ProspectivityClass(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class ProspectivityResult(ContractBase):
    record_id: str = Field(min_length=1)
    latitude: float
    longitude: float
    prospectivity_score: float = Field(ge=0, le=100)
    prospectivity_class: ProspectivityClass
    model_version: str = Field(min_length=1)

    @field_validator("latitude")
    @classmethod
    def validate_latitude(cls, value: float) -> float:
        if not -90 <= value <= 90:
            raise ValueError("latitude must be between -90 and 90")
        return value

    @field_validator("longitude")
    @classmethod
    def validate_longitude(cls, value: float) -> float:
        if not -180 <= value <= 180:
            raise ValueError("longitude must be between -180 and 180")
        return value
