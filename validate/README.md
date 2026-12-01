# validate

- `validate_extension.py`: independent check of the extension. Imports no producer module, recomputes the endpoint and counts from the 24 run records, checks receipts and the 10 sealed hashes, and confirms 4 planted corruptions are rejected. Writes results/extension-validation.json and refuses to overwrite it, so rerun it in a copy of the package with that file removed. It needs private/code/koopmotion, because the seal covers upstream files.
- `rerun_all.py`: clean rerun of all 24 runs into results/rerun/ (heavy, about 10 to 20 minutes with 6 workers).
- `compare_rerun.py`: compares results/rerun/ with results/extension/ by the protocol tolerance; writes results/rerun.json.
