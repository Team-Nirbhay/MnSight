# MnSight
MnSight is Team Nirbhay’s SIH 26009 prototype for manganese exploration and production-shortfall decision support. It brings exploration, forecasts, risk and recommendations into a single dashboard. It is a demonstration, not a validated tool for operational or geological decisions.

## What works and what does not

| Area | Implemented | Boundary |
| --- | --- | --- |
| Dashboard | React/TypeScript views for exploration, operations, forecasts, risk and recommendations; filters, accessible status states and exports | Launches with labelled sample data when no API is configured. A rendered dashboard does not verify live data. |
| Exploration | GIS feature grid and MT4 Random Forest prospectivity pipeline | The MT4 demonstration labels are synthetic and derived from model inputs. Demo predictions and scores are not geological ground truth or model validation. |
| Forecast and risk | Shared API contracts and a prepared seven-day M01 forecast; PostgreSQL/PostGIS-backed API routes | Database-backed checks require a configured database. Demo seed records are simulated; they do not provide an authoritative M01 production target. |
| Recommendations | FastAPI and a rules/constraints/ranking engine for operational decision support | Recommendations are not operational or safety authorizations. |
| Deployment | The dashboard production bundle builds and can run as a static site | The full stack requires an API runtime, a separate PostGIS database, release configuration and end-to-end verification. |

## Run the dashboard locally

From the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:3000. Run `npm run lint`, `npm test` and `npm run build` to check the frontend. See [frontend setup and API contracts](frontend/README.md).

## API and database

See the [recommendation and API guide](recommendation/README.md). From `recommendation/`, install `requirements.txt` in a Python virtual environment, set `DATABASE_URL` in the environment for your PostgreSQL/PostGIS instance, and run `uvicorn api.main:app --host 127.0.0.1 --port 8000`. Keep database credentials out of Git and frontend settings. The frontend’s API base for this local setup is `http://localhost:8000`.

For a **disposable demo database only**, enable PostGIS and run `python -m api.database.seed` from `recommendation/`. Verify `/health`, `/api/health`, and `/health/db` before testing forecast, risk or recommendations. A healthy HTTP process does not prove that the database is reachable.

For MT4 setup, see the [GIS pipeline guide](gis/06_Prospectivity/README.md) and [demo verification report](docs/MT4_DEMO_VERIFICATION_REPORT.md).

See [the private Compose release guide](docs/DEPLOYMENT.md) to run the dashboard, API and PostGIS together.

## Release checklist

1. Confirm which code, data and model artifacts the team is authorized to publish. Review every branch and Git history for secrets and restricted files before changing repository visibility.
2. Deploy the Vite build from `frontend/` and the FastAPI service with its shared schemas and approved runtime artifacts. Keep demo and production data separate.
3. Configure the dashboard's build-time API URL. Serve the API over HTTPS and use a same-origin route or explicitly allow the exact frontend origin. Do not expose credentials in the Vite bundle.
4. Verify the signed-out dashboard, its demo/live status, health checks, API-backed screens, fallback states and a mobile viewport before sharing a production link. Label any simulated outputs.
