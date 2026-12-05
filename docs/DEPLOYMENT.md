# MnSight private release candidate

This setup runs the original React dashboard, FastAPI service and PostGIS database together. It does not publish a website or make the repository public. The Docker build uses a strict file allowlist: no organization Git history, credentials, raw files, spreadsheets or confidential research documents. MT4 uses the repository's feature grid and synthetic labels for the private demonstration; the resulting estimates are not decision-grade.

## Run on a machine with Docker Compose v2

1. Copy `deploy/compose.env.example` to the repository root as `.env`. Set `MNSIGHT_DB_PASSWORD` to a new random hexadecimal password, for example from `openssl rand -hex 24`. Never commit the value.
2. Run `docker compose up --build --wait`.
3. Open `http://127.0.0.1:8080`. The only host port is loopback. Keep the database and the API off the public network.
4. Verify `/mnsight-api/health`, `/mnsight-api/health/db`, `/mnsight-api/mines` and `/mnsight-api/api/prospectivity`. The simulated database must show SIM-MINE-A and SIM-MINE-B; the GIS endpoint must return 357 synthetic predictions. The fallback M01 forecast is not verified operational data.
5. Stop with `docker compose down`. This preserves the demo volume. Do not point the initializer at an existing or real database.

The frontend and API share one origin. `/mnsight-api` is a proxy namespace. The proxy strips only that namespace, so the browser's `/mnsight-api/api/forecast/M01` request correctly reaches FastAPI at `/api/forecast/M01`. For local split-server development, set `VITE_API_BASE_URL=http://localhost:8000` (an origin, not an `/api` path).

Before a public release: use a team-authorized host and release scope; review private data and code visibility separately; add authentication/authorization for operational endpoints, TLS, database backups, and service monitoring; review resource limits and provenance. This candidate intentionally does not expose the original application publicly.
