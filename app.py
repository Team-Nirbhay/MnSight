"""Host the tested MnSight demo using the original API and built dashboard."""
import os
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from sqlalchemy.engine import make_url

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "recommendation"))
os.environ["MNSIGHT_GIS_DEMO_JSON"] = str(root / "deploy" / "mt4-demo-predictions.json")

source_db_url = os.environ.get("DATABASE_URL")
if source_db_url:
    db_url = make_url(source_db_url)
    if db_url.drivername in {"postgres", "postgresql"}:
        db_url = db_url.set(drivername="postgresql+psycopg")
    os.environ["DATABASE_URL"] = db_url.render_as_string(hide_password=False)

from api.main import app as api_app

api_app.docs_url = None
api_app.router.routes[:] = [
    route for route in api_app.router.routes
    if getattr(route, "path", None) not in {"/docs", "/docs/oauth2-redirect", "/redoc", "/openapi.json"}
]

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/mnsight-api", api_app)

@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(root / "deploy" / "dashboard.html", media_type="text/html")
