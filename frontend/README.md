# MnSight dashboard frontend

React and TypeScript frontend for the MnSight exploration and production decision-support MVP.

## Run locally

1. Install Node.js 20 or newer.
2. Run `npm install`.
3. Run `npm run dev`.
4. Open `http://localhost:3000`.

## Data source

The app uses clearly labelled prepared demonstration data until the project API is available. Copy `.env.example` to `.env.local` and set `VITE_API_BASE_URL` to the agreed backend base URL. The frontend checks `<base-url>/health`; if unavailable, it safely returns to demonstration mode and tells the user.

No API keys or secrets belong in this frontend repository.

## Verification

- `npm run lint` checks TypeScript.
- `npm test` runs frontend state and interaction tests.
- `npm run build` creates the production bundle.

The seven-day M01 forecast fallback is Chandra's validated `ProductionForecastResult` (`xgb-v1`). Each dated `predicted_production` value is displayed directly in tonnes/day without frontend conversion. Target, shortfall, and production-risk values remain unavailable until the backend supplies an authoritative horizon-specific target. Scenario impacts remain interface-only and must not be treated as model output.

## Frontend states

- Mine, region and reporting-period controls update the selected dashboard context.
- `ContentState` provides reusable empty and error panels.
- API failures show a readable fallback state and Retry action.
- Demo mode never presents sample values as validated model results.

## Accessibility

Filters have accessible names, status changes are announced, and interactive controls retain keyboard focus. Continue testing keyboard order and chart alternatives as new API-driven components are added.

## Backend handoff

Before connecting an endpoint, obtain its method, URL, query parameters, response example, empty-response schema, controlled-error schema, units, date format and identifier fields. No frontend secrets are required.

### Frozen forecast/risk contract (v1.0)

- Local backend: `http://localhost:8000`
- Forecast: `GET /api/forecast/{mine_id}?horizon_days=7`
- Risk: `GET /api/risk/{mine_id}`
- Pilot mine: `M01`; other mine IDs remain unregistered and are not hard-coded.
- Production unit: `tonnes/day`.
- JSON keeps the shared `mnsight_io` `snake_case` field names.
- The 7-day forecast is the active MVP path. The UI reserves 30/90-day options until those backend outputs are available.
- Live and fallback responses use the same TypeScript data structures.
- The frontend does not derive a target from the 150,000 TPA benchmark and does not calculate a shortfall when target is unavailable.

## Frontend completion boundary

The independent frontend includes all required dashboard views, mine/region/period controls, responsive laptop layout, light/dark themes, keyboard-visible focus, accessible modal semantics, empty/error states, risk acknowledgement, and CSV/Excel-compatible exports. Geo exports flatten coordinates into WKT so they can be opened in common spreadsheet software.

Live geological layers, forecasts, risk calculations, recommendation outputs, model confidence/accuracy, and operational telemetry still require validated dataset, GIS, backend, and AI/ML team inputs. The interface does not claim that demonstration values are validated results.
