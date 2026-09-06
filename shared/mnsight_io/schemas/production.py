from datetime import datetime
from pydantic import Field
from .common import FlexibleFeatureBase

class ProductionRecord(FlexibleFeatureBase):
    mine_id: str = Field(min_length=1)
    timestamp: datetime
    production: float = Field(ge=0)
    planned_production: float | None = Field(default=None, ge=0)
    working_hours: float | None = Field(default=None, ge=0)
    equipment_availability: float | None = Field(default=None, ge=0)
    downtime: float | None = Field(default=None, ge=0)
    blasting_delay: float | None = Field(default=None, ge=0)
    rainfall: float | None = None
    soil_moisture: float | None = None
    temperature: float | None = None
