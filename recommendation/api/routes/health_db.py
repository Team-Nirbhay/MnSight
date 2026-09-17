from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from api.database.config import get_db, engine

router = APIRouter()

@router.get("/health/db", response_model=dict, summary="Database Health Check")
def database_health_check(db: Session = Depends(get_db)):
    """
    Returns the database connectivity status.
    """
    if engine is None:
        raise HTTPException(status_code=503, detail="Database engine is not configured.")
    
    try:
        # Execute a simple query to verify connection
        db.execute(text("SELECT 1"))
        return {"database_status": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail="Database connection failed.")
