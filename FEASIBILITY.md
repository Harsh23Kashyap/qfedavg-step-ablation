# Feasibility

Checked 2026-12-05 on an arm64 MacBook (Darwin 25.6.0).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv for `requires-python = ">=3.12,<3.15"`.
- numpy 2.3.5, pytest 8.4.2, pinned in pyproject.toml and locked in uv.lock (8 packages resolved).
- No TensorFlow: version 1.10.1 has no arm64 wheel (PyPI metadata, checked 2026-12-05), so the released trainer does not run here.

## Install commands used

```
cd .
uv lock
uv sync
```

## Pinned inputs

- Upstream reference: https://github.com/litian96/fair_flearn at commit f09797113147b5ae66eb0348e93f575d5d63baed (MIT), read only, kept in private/code/.
- Paper PDF: arXiv 1905.10497v2, sha256 acb4a29d9463ab70a841fa7dab1ee152d30a0b3a49ffe928cfc88bc4369d0c35.
- Data: generated in memory by `src/qffl.py:generate_synthetic(seed)`; nothing downloaded. The authors' Drive copy was not fetched.

## Preflight

- 200 rounds at q = 1 on data seed 0: 7.6 s wall time (actual local execution). Extrapolated, not measured: 20,000 rounds about 13 minutes per run.
- Baseline, 2 arms at 2,000 rounds on data seed 0: 108 s total (results/baseline/).
- Planned extension: 3 arms on 5 datasets at 2,000 rounds, estimated 14 minutes from the baseline timing, plus about 3 minutes for a one-dataset clean rerun.
