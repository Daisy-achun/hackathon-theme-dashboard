#!/usr/bin/env python3
"""Build an HTML entry with no local script, stylesheet, JSON or image requests."""
import base64
import mimetypes
import runpy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
runpy.run_path(str(ROOT / 'scripts/build_bundle.py'), run_name='__main__')
html = (ROOT / 'theme_dashboard.html').read_text()
for f in (ROOT / 'app/assets').rglob('*'):
    if f.is_file():
        ref = f.relative_to(ROOT).as_posix()
        mime = mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
        html = html.replace(ref, 'data:' + mime + ';base64,' + base64.b64encode(f.read_bytes()).decode())
assert '<script type="module"' not in html
assert 'fetch(' not in html
out = ROOT / 'dist/miaoda/index.html'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html)
assert out.stat().st_size <= 10 * 1024 * 1024
print(f'Miaoda entry: {out} ({out.stat().st_size:,} bytes)')
