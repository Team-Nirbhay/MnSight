from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Any
from src.models import DataSource

class MineResponse(BaseModel):
    id: str = Field(..., description="Unique identifier for the mine")
    name: str = Field(..., description="Name of the mine")
    state: Optional[str] = Field(None, description="State or region")
    latitude: Optional[float] = Field(None, description="Latitude coordinate")
    longitude: Optional[float] = Field(None, description="Longitude coordinate")
    
    model_config = ConfigDict(from_attributes=True)

class ProductionForecastResponse(BaseModel):
    mine_id: str = Field(..., description="Unique identifier for the mine")
    forecast_date: Any = Field(..., description="Date of the forecast")
    predicted_tonnage: float = Field(..., description="Predicted production in metric tons")
    lower_bound_tonnage: Optional[float] = Field(None, description="Lower bound of the forecast")
    upper_bound_tonnage: Optional[float] = Field(None, description="Upper bound of the forecast")
    model_name: Optional[str] = Field(None, description="Name of the ML model used")
    model_version: Optional[str] = Field(None, description="Version of the ML model used")
    confidence: Optional[float] = Field(None, description="Confidence score")
    data_source: DataSource = Field(..., description="Provenance of the data")
    
    model_config = ConfigDict(from_attributes=True)

class RiskPredictionResponse(BaseModel):
    mine_id: str = Field(..., description="Unique identifier for the mine")
    risk_level: str = Field(..., description="Risk level classification")
    expected_shortfall: float = Field(..., description="Expected shortfall amount")
    probability: float = Field(..., description="Probability of shortfall occurring")
    model_name: Optional[str] = Field(None, description="Name of the ML model used")
    model_version: Optional[str] = Field(None, description="Version of the ML model used")
    data_source: DataSource = Field(..., description="Provenance of the data")
    
    model_config = ConfigDict(from_attributes=True)

class ProspectivityResponse(BaseModel):
    available: bool = Field(False, description="Whether prospectivity data is currently available")
    mine_id: Optional[str] = Field(None, description="Mine or spatial identifier")
    prospectivity_score: Optional[float] = Field(None, description="Prospectivity score if available")
    model_name: Optional[str] = Field(None, description="Name of the geological model used")
    model_version: Optional[str] = Field(None, description="Version of the geological model used")
    data_source: Optional[DataSource] = Field(None, description="Provenance of the data")
    message: str = Field(
        "Prospectivity data and ML models are not yet implemented.", 
        description="Reason for unavailability"
    )
