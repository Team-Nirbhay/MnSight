import sys
from pathlib import Path

# Inject canonical shared/mnsight_io path
base_dir = Path(__file__).resolve().parent.parent.parent.parent / "Frontend" / "shared"
sys.path.append(str(base_dir))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes.health import router as health_router
from api.routes.health_db import router as health_db_router
from api.routes.recommendations import router as recommendations_router
from api.routes.mines import router as mines_router
from api.routes.contract import router as contract_router

app = FastAPI(
    title="Recommendation Engine API",
    description=(
        "FastAPI layer for the Mining Recommendation Engine MVP. "
        "Note: Recommendation outputs are decision-support recommendations "
        "and do not replace required operational/safety authorization."
    ),
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, tags=["Health"])
app.include_router(health_db_router, tags=["Health"])
app.include_router(recommendations_router, tags=["Recommendations"])
app.include_router(recommendations_router, prefix="/api", tags=["Recommendations"])
app.include_router(mines_router, tags=["Mines"])
app.include_router(contract_router, prefix="/api", tags=["Frontend Contracts"])
