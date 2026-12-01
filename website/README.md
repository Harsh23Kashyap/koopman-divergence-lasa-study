# website

Static site for the study, built with Vite and TypeScript. Data comes only from validated results: `build/project_data.py` writes public/data.json and stops if a validation did not pass or an input hash changed; `build/check_projection.py` compares the built data back to claims.json and results/.

- Install: `npm ci`
- Build: `npm run build` (writes dist/)
- Check: `npm run check`
- Preview: `npm run preview` (binds 127.0.0.1)
- Base path: set `SITE_BASE` to the path the host serves the site under (default `./`), then rebuild.
- Export check: `python3 tools/check_export.py <exported json>`

UI-SPEC.md describes the design, palette.json the color pairs and their contrast.
