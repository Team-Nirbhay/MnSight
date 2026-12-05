#!/usr/bin/env bash
set -euo pipefail
npm --prefix frontend ci --no-audit --no-fund
npm --prefix frontend run lint
npm --prefix frontend test
VITE_API_BASE_URL=/mnsight-api npm --prefix frontend run build
mkdir -p public
cp -r frontend/dist/assets public/
cp frontend/dist/index.html deploy/dashboard.html
python - <<'PYHTML'
from pathlib import Path
import re
p=Path('deploy/dashboard.html')
s=p.read_text()
banner='<aside role="note" style="padding:.5rem;text-align:center;background:#fef3c7;color:#713f12;font:700 13px system-ui">MnSight demo · Simulated records and synthetic GIS outputs; not for operational decisions.</aside>'
s,count=re.subn(r'(<body\b[^>]*>)',lambda m:m[0]+banner,s,count=1,flags=re.IGNORECASE)
assert count==1
assets=Path('frontend/dist/assets')
def checked_asset(url):
    m=re.fullmatch(r'/assets/([A-Za-z0-9_.-]+)', url)
    if not m: raise ValueError('Unexpected nonlocal Vite asset URL: '+url)
    return (assets / m[1]).read_text(encoding='utf-8')
def inline_js(m):
    js=checked_asset(m[1])
    if re.search(r'</script', js, re.IGNORECASE): raise ValueError('Vite output includes an unsafe closing script tag')
    return '<script type="module">'+js+'</script>'
def inline_css(m):
    css=checked_asset(m[1])
    if re.search(r'</style', css, re.IGNORECASE): raise ValueError('Vite output includes an unsafe closing style tag')
    return '<style>'+css+'</style>'
s,js_count=re.subn(r'<script\b[^>]*\bsrc="(/assets/[^"]+\.js)"[^>]*>\s*</script>',inline_js,s)
s,css_count=re.subn(r'<link\b[^>]*\bhref="(/assets/[^"]+\.css)"[^>]*>',inline_css,s)
assert js_count==1 and css_count==1, 'Expected one self-contained Vite bundle and stylesheet'
p.write_text(s,encoding='utf-8')
PYHTML
