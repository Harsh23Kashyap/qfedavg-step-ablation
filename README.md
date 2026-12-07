# Loss weighting against step length in q-FedAvg

This project asks one question about q-FedAvg from Li, Sanjabi, Beirami and Smith, "Fair Resource Allocation in Federated Learning" (ICLR 2020): on the Synthetic (1, 1) federated task, does q = 1 lower device accuracy variance because it weights each sampled device by its loss, or because of its adaptive server step length?

## Finding

An ablation arm, step_only, keeps the q = 1 step length and uses uniform weights. Its device test accuracy variance minus that of q = 1 has a mean of 300.5 percent squared, 95% t interval 177.9 to 423.2, over n = 5 data seeds, and is positive on 5 of 5 seeds. Mean variance is 1409.5 at q = 0, 1278.7 for step_only and 978.1 at q = 1 (the control). In this setup the loss weighting carries most of the drop. It costs accuracy: mean average test accuracy falls from 71.2% at q = 0 to 60.2% at q = 1.

Main limit: 2,000 rounds (10% of the paper's 20,000) on regenerated data, and the baseline did not reproduce the paper's worst 10% accuracy result. Details in FINDINGS.md and CLAIMS.md.

## What is here

- Reproduced: a separately implemented NumPy version of q-FedAvg (src/qffl.py). On the development seed, only the variance ordering of Table 1's Synthetic row reproduced (1402 against 961; paper 724 against 472). BASELINE_FIDELITY.md has the full comparison.
- Extended and measured: the step_only ablation on 5 held-out data seeds under a protocol sealed before the run (PROTOCOL.md, results/freeze.json).
- The application: a static site in website/ that shows each seed's 100 devices on a ruler per arm, a chart of the per-seed gap with its interval, and an exportable seed card.

## Install and run

Needs uv 0.11 or later and Python 3.12 to 3.14. From this folder:

```
uv sync --frozen
.venv/bin/python -m pytest -q tests
.venv/bin/python validate/validate_extension.py "$(mktemp -d)/extension-validation.json"
```

The validator recomputes the primary endpoint from the saved outputs in results/extension/ and needs no training. The full extension (15 runs, 2,000 rounds each) and the clean rerun of seed 1 are in HANDOFF.md; they write into new results folders and refuse to overwrite.

Site (needs Node and npm):

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

## Evidence labels

- actual local execution: the baseline, the 15 extension runs and the analysis.
- separately implemented local validation: validate/validate_extension.py (150 of 150 checks, 6 of 6 planted corruptions rejected).
- clean rerun: seed 1, all 3 arms, 339 of 339 values matched within 1e-9.
- locally QA checked: the site (40 of 40 checks).
- unrun: the released TensorFlow code, a 20,000-round run, clean reruns of seeds 2 to 5.

## Limits

The result covers this reimplementation on regenerated Synthetic data only. The upstream generator sets no seed, so these are not the authors' datasets. Models are not converged at 2,000 rounds (q = 0 average 71.2% here against 80.8% in the paper). Training uses cross entropy only, as the upstream code does. The paper does not test this ablation, so nothing here contradicts it.

## Licenses and credits

Our code is under the MIT License (LICENSE). The q-FFL method and the Synthetic generator come from the paper and its MIT-licensed code at https://github.com/litian96/fair_flearn; no upstream file is copied here. THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md list every source.

Written with AI assistance and checked by the author. This is an independent study, not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
