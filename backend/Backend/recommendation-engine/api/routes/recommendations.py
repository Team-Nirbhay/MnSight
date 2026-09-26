import logging
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from api.schemas.request import RecommendationRequest
from api.services.engine_service import process_recommendation_request
from api.database.config import get_db
from src.models import EngineResponse

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post(
    "/recommendations", 
    response_model=EngineResponse, 
    summary="Generate Recommendations"
)
def get_recommendations(request: RecommendationRequest, db: Session = Depends(get_db)):
    """
    Generates operational recommendations based on the provided input.
    
    Note: Recommendation outputs are for decision-support only and do not replace 
    required operational/safety authorization.
    """
    try:
        response = process_recommendation_request(request, db=db)
        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Unexpected engine failure")
        # Do not expose internal error details directly in production, but for MVP it's helpful
        raise HTTPException(status_code=500, detail="Unexpected engine failure")

@router.get(
    "/recommendations/{mine_id}",
    response_model=EngineResponse,
    summary="Get Recommendations for a specific mine"
)
def get_recommendations_for_mine(mine_id: str, db: Session = Depends(get_db)):
    """
    Generates operational recommendations for a given mine using the database.
    """
    request = RecommendationRequest(mine_id=mine_id)
    try:
        response = process_recommendation_request(request, db=db)
        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Unexpected engine failure")
        raise HTTPException(status_code=500, detail="Unexpected engine failure")
