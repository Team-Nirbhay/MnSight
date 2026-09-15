from pydantic import Field, field_validator
from .common import ContractBase

class Mine(ContractBase):
    mine_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    region: str | None = None
    latitude: float
    longitude: float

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
