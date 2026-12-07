# website

Static Vite site. `npm ci`, then `npm run build` (projects the results into data and builds dist/), `npm run check` (compares every projected field back to the results), `npm run preview` (127.0.0.1 only). SITE_BASE sets the base path at build time; the default is `./`.

- build/project_data.py and build/check_projection.py: data projection and its check.
- tools/check_export.py: checks an exported seed card (hash, claim ids, device values).
- UI-SPEC.md: the design spec; UNSLOP_REVIEW.md: the design review.
