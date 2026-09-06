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
- `npm run build` creates the production bundle.

Current forecasts, risk levels, and scenario impacts are interface samples. Replace them only with outputs supplied through the agreed I/O contracts and validated by the responsible modules.
