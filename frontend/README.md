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

Current forecasts, risk levels, and scenario impacts are interface samples. Replace them only with outputs supplied through the agreed I/O contracts and validated by the responsible modules.

## Frontend states

- Mine, region and reporting-period controls update the selected dashboard context.
- `ContentState` provides reusable empty and error panels.
- API failures show a readable fallback state and Retry action.
- Demo mode never presents sample values as validated model results.

## Accessibility

Filters have accessible names, status changes are announced, and interactive controls retain keyboard focus. Continue testing keyboard order and chart alternatives as new API-driven components are added.

## Backend handoff

Before connecting an endpoint, obtain its method, URL, query parameters, response example, empty-response schema, controlled-error schema, units, date format and identifier fields. No frontend secrets are required.

## Frontend completion boundary

The independent frontend includes all required dashboard views, mine/region/period controls, responsive laptop layout, light/dark themes, keyboard-visible focus, accessible modal semantics, empty/error states, risk acknowledgement, and CSV/Excel-compatible exports. Geo exports flatten coordinates into WKT so they can be opened in common spreadsheet software.

Live geological layers, forecasts, risk calculations, recommendation outputs, model confidence/accuracy, and operational telemetry still require validated dataset, GIS, backend, and AI/ML team inputs. The interface does not claim that demonstration values are validated results.
