from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List

from api.database.config import get_db
from api.database.repository import DatabaseRepository
from api.schemas.response import MineResponse, ProspectivityResponse, ProductionForecastResponse, RiskPredictionResponse
from api.services.ml_service import MLService
from src.models import DataSource

router = APIRouter()

@router.get("/mines", response_model=List[MineResponse], summary="Get all mines")
def get_mines(db: Session = Depends(get_db)):
    repo = DatabaseRepository(db)
    mines = repo.list_mines()
    # Pydantic's from_attributes=True will parse SQLAlchemy objects
    return mines

@router.get("/mines/{mine_id}", response_model=MineResponse, summary="Get a specific mine")
def get_mine(mine_id: str, db: Session = Depends(get_db)):
    repo = DatabaseRepository(db)
    try:
        mine = repo.get_mine(mine_id)
        return mine
    except ValueError as e:
        if "not found in database" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        raise

@router.get("/forecast/{mine_id}", response_model=ProductionForecastResponse, summary="Get production forecast for a mine")
def get_forecast(mine_id: str, db: Session = Depends(get_db)):
    repo = DatabaseRepository(db)
    try:
        repo.get_mine(mine_id) # Validates mine exists
        ml_service = MLService(db)
        
        model_forecast = ml_service.get_production_forecast(mine_id)
        if model_forecast:
            return ProductionForecastResponse(
                mine_id=mine_id,
                forecast_date=model_forecast.forecast_date,
                predicted_tonnage=model_forecast.predicted_tonnage,
                lower_bound_tonnage=model_forecast.lower_bound_tonnage,
                upper_bound_tonnage=model_forecast.upper_bound_tonnage,
                model_name=model_forecast.model_name,
                model_version=model_forecast.model_version,
                confidence=model_forecast.confidence,
                data_source=DataSource(model_forecast.data_source.value)
            )
            
        # Fallback to simulated fallback
        sim_forecast = repo.get_forecast(mine_id)
        return ProductionForecastResponse(
            mine_id=mine_id,
            forecast_date=sim_forecast.forecast_date,
            predicted_tonnage=sim_forecast.predicted_tonnage,
            lower_bound_tonnage=sim_forecast.lower_bound_tonnage,
            upper_bound_tonnage=sim_forecast.upper_bound_tonnage,
            data_source=sim_forecast.data_source
        )
    except ValueError as e:
        if "not found in database" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        raise

@router.get("/risk/{mine_id}", response_model=RiskPredictionResponse, summary="Get shortfall risk for a mine")
def get_risk(mine_id: str, db: Session = Depends(get_db)):
    repo = DatabaseRepository(db)
    try:
        repo.get_mine(mine_id) # Validate mine
        ml_service = MLService(db)
        model_risk = ml_service.get_risk_prediction(mine_id)
        
        if model_risk:
            return RiskPredictionResponse(
                mine_id=mine_id,
                risk_level=model_risk.risk_level,
                expected_shortfall=model_risk.expected_shortfall,
                probability=model_risk.probability,
                model_name=model_risk.model_name,
                model_version=model_risk.model_version,
                data_source=DataSource(model_risk.data_source.value)
            )
            
        # Fallback to simulated fallback
        sim_risk = repo.get_risk(mine_id)
        return RiskPredictionResponse(
            mine_id=mine_id,
            risk_level=sim_risk.risk_level,
            expected_shortfall=sim_risk.expected_shortfall,
            probability=sim_risk.probability,
            data_source=sim_risk.data_source
        )
    except ValueError as e:
        if "not found in database" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        raise

@router.get("/prospectivity", response_model=ProspectivityResponse, summary="Get prospectivity data")
def get_prospectivity():
    ml_service = MLService(db=None)

    results = ml_service.get_prospectivity()
    if results:
        avg_score = round(float(sum(r.prospectivity_score for r in results) / len(results)), 2)
        return ProspectivityResponse(
            available=True,
            mine_id="BALAGHAT-AOI-357",
            prospectivity_score=avg_score,
            model_name="MT4 Random Forest (DEMO)",
            model_version="mt4-demo-rf-v1",
            data_source=DataSource.MODEL_DERIVED,
            message="DEMO / SYNTHETIC MODEL: 357 cells predicted. NOT VALIDATED GEOLOGICAL PROSPECTIVITY. Query /api/prospectivity for full spatial cell contract."
        )
    return ProspectivityResponse(
        available=False,
        message="Prospectivity data and ML models are not yet implemented."
    )

