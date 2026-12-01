# Amendment 1: relative toolkit path in the run code

Date: 2026-12-01. Stage 19 correction, made after the audit (AUDIT.md) and the final verification found hard-coded home-directory paths in 5 of the release scripts (public-release privacy scan, 5 findings).

## What changed

Path lookups only. No method, seed, cohort, endpoint, margin, threshold or analysis step changed.

- scripts/run_extension.py line 10 (sealed), scripts/analyze_extension.py line 14, scripts/baseline_dev.py line 9 and scripts/dev_variant.py line 8: the `sys.path` line that finds the toolkit is now `os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")`, where PKG is the package folder computed from the file's own location. With the layout `<root>/projects/study-015` and `<root>/toolkit`, this resolves to the same folder as the old absolute path.
- validate/compare_rerun.py (not sealed): the commands it records are relative to the research root, and two optional arguments name the rerun directory and the output file under results/, so a later comparison writes its own record and never touches results/rerun.json. With no arguments it compares results/rerun/ as before.

## What was kept

- The 5 original files and the original seal are kept byte for byte in private/amendment-1/original/ (private because they hold the home-directory path). The original seal is also kept as results/freeze-pre-amendment-1.json; its hash for scripts/run_extension.py (69cd6d2b...) matches the kept copy.
- results/extension/, results/baseline/, results/dev/, results/rerun/, results/extension-endpoint.json, results/extension-validation.json and results/rerun.json are first outputs and are not edited. They were produced by the original code.

## New seal and checks

- results/freeze.json is a new seal (label `amendment-1`) over the same 10 files as before plus this file. The other 9 hashes are unchanged.
- Check run, in a copy of the package under the shared cache (not in results/): the amended scripts/run_extension.py checks the new seal, skips the 23 existing outputs and produces leaf1-paper-seed0 again under prt heavy with the locked venv; that output is compared field by field with results/extension/leaf1-paper-seed0.json. The amended scripts/analyze_extension.py recomputes the endpoint in the same copy and is compared with results/extension-endpoint.json. If either does not match, the non-match is reported and results/extension/ stays the result of record.
- Not rerun with the amended code: the other 23 cohort runs, baseline_dev.py and dev_variant.py. Their only change is the import path line.
