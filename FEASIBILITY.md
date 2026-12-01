# Feasibility: study-015

Checked 2026-12-01 on the local laptop (Apple Silicon, macOS 26.6), CPU only.

## Tools and versions

- uv 0.11.31, CPython 3.11.15.
- Pins (environment/pyproject.toml, locked in environment/uv.lock): numpy 1.26.4, scipy 1.14.1, matplotlib 3.9.4, torch 2.5.1, pyLasaDataset 0.1.1, PyYAML 6.0.2, pytest 8.3.4. These sit inside the upstream ranges in requirements.txt (numpy below 2.0, scipy below 1.15, torch below 2.6).

## Install commands actually used

```
cd environment
uv lock -p python3.11
uv sync -p python3.11
```

Both exited 0 (logs: environment/lock.log, environment/sync.log).

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| KoopMotion code | commit 26bf433bed22ad4da08d1c507b405634e38e558f | loss.py 2355b2008865456b64cb28626e2bc2131d132a896b8a8a72cc08293d81edfb9d; koopman_model.py 2bd9feec04dfbd266203cad05380885dba5267951ff66494f2a3b7276d63b84f; rff.py c499492d4bc726c7618436cd0364e38c452af230bbe6beee39214432d55afd8e |
| LASA data | pyLasaDataset 0.1.1 wheel, hash in uv.lock | n/a |
| uv.lock | as committed in this package | e5cf51b981738377b31ef1f0e3ce65c95cf82250e0c6d222ec8300d921929ca2 |

## Preflight

- Import check: torch 2.5.1, numpy 1.26.4, scipy 1.14.1 import; pyLasaDataset finds its bundled DataSet folder.
- Data check: our Bended Line pairs from pyLasaDataset equal the shipped data/lasa_bended_line/train.npy exactly (shape 2 by 168 by 2, max absolute difference 0.0; results/baseline/data-check.json).
- Timing: see BASELINE_FIDELITY.md Verdict for seconds per training run on the development slice.
- Disk: package working data well under 1 GB; the venv sits in environment/.venv and is excluded from manifests.
