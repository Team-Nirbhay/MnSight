from fastapi import APIRouter

router = APIRouter()

@router.get("/health", response_model=dict, summary="Health Check")
def health_check():
    """
    Returns the health status of the API.
    """
    return {"status": "ok"}
