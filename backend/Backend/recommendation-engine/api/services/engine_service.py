from datetime import date

from sqlalchemy.orm import Session
from fastapi import HTTPException
from src.engine import run_engine
from src.models import (
    EngineResponse,
    MineOperationalInput,
    ProductionForecast,
    ProductionTarget,
    ShortfallRisk,
    DataSource,
)
from api.schemas.request import RecommendationRequest
from api.database.repository import DatabaseRepository


def _build_m01_fallback_input() -> MineOperationalInput:
    """
    Constructs a synthetic MineOperationalInput for the M01 pilot mine.

    Uses the same deterministic values produced by the /api/forecast and
    /api/risk contract endpoints so that downstream engine results are
    consistent with the rest of the API surface.  Every field is marked
    SIMULATED so consumers can distinguish fallback data from verified
    production records.
    """
    today = date.today()
    return MineOperationalInput(
        mine_id="M01",
        current_forecast=ProductionForecast(
            forecast_date=today,
            predicted_tonnage=1000.0,     # matches contract.py fallback
            data_source=DataSource.SIMULATED,
        ),
        target=ProductionTarget(
            target_date=today,
            target_tonnage=1000.0,        # safe synthetic placeholder
            data_source=DataSource.SIMULATED,
        ),
        shortfall_risk=ShortfallRisk(
            risk_level="low",
            expected_shortfall=0.0,       # matches contract.py: no shortfall
            probability=0.0,
            data_source=DataSource.SIMULATED,
        ),
        equipment_fleet=[],
        schedules=[],
        blasting_schedules=[],
        constraints=[],
    )


def process_recommendation_request(request: RecommendationRequest, db: Session = None) -> EngineResponse:
    """
    Decouples the API layer from direct engine invocation handling.
    Safely unpacks the request model and passes it to the engine.
    """
    op_input = request.operational_input
    
    if not op_input and request.mine_id:
        if not db:
            raise HTTPException(status_code=503, detail="Database connection unavailable")
        
        repo = DatabaseRepository(db)
        try:
            op_input = repo.get_mine_operational_input(request.mine_id)
        except ValueError as e:
            if "not found in database" in str(e):
                # M01 canonical pilot mine: use deterministic fallback
                if request.mine_id == "M01":
                    op_input = _build_m01_fallback_input()
                else:
                    raise HTTPException(status_code=404, detail=str(e))
            else:
                raise e
            
    if not op_input:
        raise HTTPException(status_code=422, detail="Either mine_id or operational_input must be provided")

    return run_engine(
        operational_input=op_input,
        context=request.context,
        ranking_weights=request.ranking_weights,
        optimization_config=request.optimization_config
    )
