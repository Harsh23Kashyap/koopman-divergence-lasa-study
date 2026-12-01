# scripts

- `run_one.py <shape> <code|paper> <seed>`: one training and scoring run; prints one JSON record.
- `run_extension.py`: the sealed run of 12 shapes by 2 terms at seed 0. Refuses to start if results/freeze.json does not match, and never overwrites a result.
- `analyze_extension.py`: paired t interval on ln(SEA_paper / SEA_code); writes results/extension-endpoint.json and refuses to overwrite.
- `baseline_dev.py`, `dev_variant.py`: pre-seal runs on the development shape Bended Line.

Scripts add the toolkit to sys.path as ../../toolkit from the package folder (AMENDMENT-1.md); the versions that ran, with the old absolute path, are in private/amendment-1/original/. Run heavy commands through `python3 -m prt heavy -- <command>` from the toolkit.
