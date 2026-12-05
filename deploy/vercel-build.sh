#!/usr/bin/env bash
set -euo pipefail
npm --prefix frontend ci --no-audit --no-fund
npm --prefix frontend run lint
npm --prefix frontend test
VITE_API_BASE_URL=/mnsight-api npm --prefix frontend run build
mkdir -p public
cp -r frontend/dist/assets public/
cp frontend/dist/index.html deploy/dashboard.html

python - <<'PY'
from pathlib import Path
p=Path('deploy/dashboard.html')
s=p.read_text()
s=s.replace('<body>','<body><aside role="note" style="padding:.5rem;text-align:center;background:#fef3c7;color:#713f12;font:700 13px system-ui">MnSight demo · Simulated records and synthetic GIS outputs; not for operational decisions.</aside>',1)
p.write_text(s)
PY
