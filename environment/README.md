# Environment setup on a fresh machine

Needs uv (0.11 or later) and network access to PyPI once. No GPU, no TensorFlow, no data download.

```
cd qfedavg-step-ablation
uv sync --frozen
.venv/bin/python -m pytest -q tests
```

`uv sync --frozen` installs exactly the versions in `uv.lock` (numpy 2.3.5, pytest 8.4.2) into `.venv/`. uv picks any CPython from 3.12 to 3.14; this package was locked and tested with 3.13.14.

The Synthetic data is regenerated from a seed inside `src/qffl.py`, so a run needs no input files.
