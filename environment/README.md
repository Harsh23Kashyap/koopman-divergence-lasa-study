# Environment: study-015

Python 3.11 managed by uv, pinned in pyproject.toml and locked in uv.lock (41 packages resolved).

On a fresh machine:

```
cd environment
uv sync -p python3.11
.venv/bin/python -c "import torch, numpy, scipy, pyLasaDataset; print(torch.__version__)"
```

Upstream code is a private clone of https://github.com/alicekl/koopmotion at commit 26bf433bed22ad4da08d1c507b405634e38e558f in private/code/koopmotion (MIT). It is not pip-installed; src/koopstudy.py adds its src/ folder to sys.path. Clone it there with `git clone https://github.com/alicekl/koopmotion private/code/koopmotion && git -C private/code/koopmotion checkout 26bf433`.

Data: the LASA recordings ship inside the pyLasaDataset 0.1.1 wheel; nothing else is downloaded. tensorboard is not installed because the study does not import the upstream train.py, which opens a SummaryWriter at import.

Run heavy commands through the toolkit queue:

```
cd <workspace>/toolkit && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/<runner>.py
```
