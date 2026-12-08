# website

Static site for this study: one two-case comparison view, one chart of revised counts by overlap half, and a case-note export.

- `npm ci`, then `npm run build` (runs build/project_data.py, then Vite; output in dist/).
- `npm run check`: build/check_projection.py recomputes the projected cases, strata and data_sha256 from results/.
- `python3 tools/check_export.py <case-note.json>`: ties an exported note back to the study data.
- `npm run preview`: serves dist/ on 127.0.0.1.
- `SITE_BASE`: the path the host serves the site under (default `./`).

Design notes: UI-SPEC.md and UNSLOP_REVIEW.md.
