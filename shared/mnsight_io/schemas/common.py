from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

SCHEMA_VERSION = "1.0"

class ContractBase(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: str = Field(default=SCHEMA_VERSION)
    timestamp: datetime | None = None

class FlexibleFeatureBase(BaseModel):
    model_config = ConfigDict(extra="allow")
    schema_version: str = Field(default=SCHEMA_VERSION)
