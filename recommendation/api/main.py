import sys
from pathlib import Path

# Inject canonical shared package path
current = Path(__file__).resolve().parent
repo_root = current
while repo_root.parent != repo_root and not (repo_root / "shared" / "mnsight_io").exists():
    repo_root = repo_root.parent

sys.path.insert(0, str(repo_root))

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
    allow_origins=[
    "http://localhost:3000",
    "http://localhost:3001",
    "http://localhost:3002",
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, tags=["Health"])
app.include_router(health_router, prefix="/api", tags=["Health"])
app.include_router(health_db_router, tags=["Health"])
app.include_router(recommendations_router, tags=["Recommendations"])
app.include_router(recommendations_router, prefix="/api", tags=["Recommendations"])
app.include_router(mines_router, tags=["Mines"])
app.include_router(contract_router, prefix="/api", tags=["Frontend Contracts"])
