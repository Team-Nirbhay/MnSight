from pydantic import Field, field_validator
from .common import FlexibleFeatureBase

class ExplorationFeatureRecord(FlexibleFeatureBase):
    record_id: str = Field(min_length=1)
    mine_id: str | None = None
    latitude: float
    longitude: float
    geology_features: dict[str, float | str] | None = None
    drilling_features: dict[str, float | str] | None = None
    red: float | None = None
    green: float | None = None
    NIR: float | None = None
    swir_features: dict[str, float | str] | None = None
    NDVI: float | None = None
    NDWI: float | None = None
    elevation: float | None = None
    slope: float | None = None
    aspect: float | None = None
    label: int | None = Field(default=None, ge=0, le=1)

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
