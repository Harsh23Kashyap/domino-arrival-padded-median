# Website

Static site for the Domino arrival-time study. `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `build/project_data.py` builds `public/data.json` from the validated results only; `npm run check` compares every projected field back. `tools/check_export.py <file>` checks an exported evidence record, run from the package folder. Base path: set `SITE_BASE` at build time (default `./`). Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.
