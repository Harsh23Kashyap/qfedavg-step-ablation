# Claims

Every sentence and number for the site and the email. Evidence paths are relative to the package root.

## C1

Loss weighting carries most of q-FedAvg's variance drop here. The step_only arm minus q = 1 has a mean device accuracy variance gap of 300.5 percent squared, 95% interval 177.9 to 423.2, over 5 data seeds.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/D/mean, results/extension-analysis.json#/D/ci95, results/extension-validation.json#/recomputed
- Display values: 300.5, 95%, 177.9, 423.2, 5, 1

## C2

The gap is positive on 5 of 5 seeds, ranging from 157.4 to 422.7 percent squared.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/seeds_with_D_positive, results/extension-analysis.json#/per_seed
- Display values: 5, 157.4, 422.7

## C3

Mean device test accuracy variance is 1409.5 at q = 0, 1278.7 for step_only and 978.1 at q = 1.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/per_seed
- Display values: 1409.5, 1278.7, 978.1, 0, 1

## C4

There was an effect to attribute: q = 0 minus q = 1 variance has a mean of 431.4, 95% interval 266.5 to 596.2.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/precondition_q0_minus_q1
- Display values: 431.4, 95%, 266.5, 596.2, 0, 1

## C5

At q = 1 the 5 highest-loss of 10 sampled devices get a mean 0.748 share of each round's weight, above 0.5 on 5 of 5 seeds.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/mechanism_q1_high_loss_share
- Display values: 1, 5, 10, 0.748, 0.5

## C6

Part of the drop comes from lowering the top: mean average accuracy is 71.2% at q = 0 and 60.2% at q = 1, and q = 1 is lower on 5 of 5 seeds by 5.8 to 17.3 points.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/per_seed
- Display values: 71.2%, 60.2%, 0, 1, 5, 5.8, 17.3

## C7

The baseline did not reproduce the paper's worst 10% gain: 0.0% at both q = 0 and q = 1 on the development seed at 2,000 rounds, against 18.8% and 31.1% in the paper.

- Label: separately implemented local validation
- Evidence: BASELINE_FIDELITY.md, results/baseline/seed0_r2000.json
- Display values: 10%, 0.0%, 0, 1, 2,000, 18.8%, 31.1%

## C8

An independent validator passed 150 of 150 checks and rejected 6 of 6 planted corruptions; a clean rerun of seed 1 matched 339 of 339 values within 1e-9.

- Label: clean rerun
- Evidence: results/extension-validation.json#/passed, results/rerun.json#/values_compared
- Display values: 150, 6, 1, 339, 1e-9

## C9

Scope: a NumPy reimplementation on regenerated Synthetic data at 2,000 rounds, 10% of the paper's 20,000; no claim about the released code or the authors' data.

- Label: separately implemented local validation
- Evidence: PROTOCOL.md, FEASIBILITY.md
- Display values: 2,000, 10%, 20,000
