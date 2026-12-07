# Baseline fidelity: q-FFL, Synthetic, q = 0 against q = 1

Written 2026-12-05 before the baseline ran. Results are appended under Verdict.

## Reported

Li, Sanjabi, Beirami and Smith, ICLR 2020, Table 1 (page 6), Synthetic row, test accuracy across 100 devices, mean and std over 5 random partitions, 20,000 rounds:

- q = 0: average 80.8 +/- .9, worst 10% 18.8 +/- 5.0, best 10% 100.0 +/- 0.0, variance 724 +/- 72.
- q = 1: average 79.0 +/- 1.2, worst 10% 31.1 +/- 1.8, best 10% 100.0 +/- 0.0, variance 472 +/- 14.

The claim under test is the ordering: q = 1 raises worst 10% accuracy and lowers variance, at a cost of under 2 points of average accuracy.

## Ours

Evidence label: separately implemented local validation (NumPy, src/qffl.py), not a run of the released TensorFlow 1.10 code. The authors release no logs, accuracy files or checkpoints, so this is the smallest run that can show the ordering.

Setting differences:

- Data: regenerated with the upstream generator's recipe (alpha = beta = 1, 100 devices) under a seeded NumPy Generator. Upstream sets no seed, so our datasets are not the authors' copy. Data seed 0 gives 35,621 samples, against 12,697 in the paper; the lognormal(4, 2) sample counts have a heavy tail and this seed draws larger devices.
- Development slice: data seed 0 only (one partition, not 5).
- Rounds: 2,000, not 20,000. A 200-round preflight took 7.6 s, so 20,000 rounds would take about 13 minutes per run, which does not fit the time box.
- Model: zero initialisation instead of Glorot; cross entropy only, matching upstream, where the L2 regulariser is built but never added to the loss.
- Kept from upstream: 10 devices per round drawn with weights proportional to training size (sampling mode 2, seed round + 4), lr 0.1, batch 10, 1 local epoch, L = 1/lr, q-FedAvg aggregation with sum of h in the denominator, loss computed on the device's full training data at the global model.
- Metrics read at the final round on the test split. Worst 10% and best 10% are the mean accuracy of the lowest and highest 10 devices; variance is the population variance of device accuracy in percent squared; average is over test points.

## Tolerance

Stated before running. Because data and rounds differ, absolute numbers are not expected to match. The baseline counts as reproduced when, on data seed 0 at 2,000 rounds:

1. worst 10% at q = 1 exceeds q = 0 by at least 5 points (paper: 12.3 points);
2. variance at q = 1 is at least 15% below q = 0 (paper: 35% below);
3. average accuracy at q = 1 is no more than 4 points below q = 0 (paper: 1.8 points).

If 1 or 2 fails, the ordering is not reproduced at this scale and the discrepancy is recorded before any extension design uses it.

## Verdict

Run 2026-12-05 (actual local execution, separately implemented local validation): `scripts/baseline_dev.py 0 2000 seed0_r2000.json` under `prt heavy`, exit 0, 108 s. Output `results/baseline/seed0_r2000.json` (sha256 2e0055da...de83d), receipt `results/baseline/seed0_r2000.receipt.json.gz`.

| Metric (test, 100 devices) | q = 0 | q = 1 | Paper q = 0 | Paper q = 1 |
|---|---|---|---|---|
| Average (over points) | 66.0 | 56.8 | 80.8 | 79.0 |
| Worst 10% | 0.0 | 0.0 | 18.8 | 31.1 |
| Best 10% | 99.9 | 90.2 | 100.0 | 100.0 |
| Variance (pct squared) | 1402 | 961 | 724 | 472 |

Against the tolerance:

1. Worst 10% gain: 0.0 points, needed 5. Fail. 34 of 100 devices score 0% at q = 0 and 31 of 100 at q = 1, so the bottom 10% sits on the floor in both arms.
2. Variance: 31.5% lower at q = 1 (1402 to 961), needed 15%. Pass.
3. Average cost: 9.2 points, allowed 4. Fail.

Verdict: outside tolerance. The variance ordering reproduces on this slice; the worst 10% ordering does not, and the average accuracy cost is about 5 times the paper's. Of the 25 devices with the lowest q = 0 accuracy, the mean gain at q = 1 is 11.1 points (sd 22.2), while 44 of 100 devices lose accuracy and 22 gain; the drop in best 10% (99.9 to 90.2) shows part of the variance fall comes from lowering the top. Likely causes, untested: 2,000 rounds against 20,000 (average 66.0 against 80.8 says the model is far from converged) and a seed-0 dataset 2.8 times larger than the authors' (35,621 against 12,697 samples). Decision: keep the separately implemented pipeline, do not claim the worst 10% result, and move the extension's primary endpoint to device accuracy variance, the one metric whose ordering reproduced. A 20,000-round baseline on the authors' Drive data stays unrun (see PROTOCOL.md, Unrun).
