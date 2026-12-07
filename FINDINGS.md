# Findings

Question: on the Synthetic (1, 1) federated task, does q-FedAvg at q = 1 lower device accuracy variance because it weights each sampled device by its loss, or because of its adaptive server step length? This is a step-length ablation of Li, Sanjabi, Beirami and Smith, "Fair Resource Allocation in Federated Learning" (ICLR 2020), run on a separately implemented NumPy version of q-FedAvg.

## Primary result

The loss weighting carries most of the variance drop in this setup. The step_only arm uses the q = 1 step length with uniform weights. Its device test accuracy variance minus that of q = 1 (D) has a mean of 300.5 percent squared, sd 98.8, 95% t interval 177.9 to 423.2, over n = 5 data seeds. D is positive on 5 of 5 seeds (per seed: 422.7, 353.7, 296.4, 157.4, 272.5). Under the sealed protocol's rule, this supports the hypothesis that the weighting carries the effect. Label: actual local execution, checked by separately implemented local validation.

## Control beside it

- q = 1 (the control, same step length as step_only, loss weighted): mean variance 978.1 percent squared across 5 seeds (range 868.1 to 1185.3).
- step_only: mean variance 1278.7 (range 1043.1 to 1461.0).
- q = 0 (FedAvg, the scale anchor): mean variance 1409.5 (range 1352.5 to 1478.3).
- Precondition: variance(q = 0) minus variance(q = 1) has a mean of 431.4, 95% interval 266.5 to 596.2, so there was an effect to attribute.
- Step length alone gives a smaller drop: q = 0 minus step_only is 130.8 percent squared on the mean of 5 seeds, against 431.4 for q = 1.

## Mechanism and cost

- At q = 1, the 5 highest-loss of the 10 sampled devices get a mean 0.748 share of each round's weight (95% interval 0.724 to 0.772), above 0.5 on 5 of 5 seeds. In step_only that share is 0.5 by construction.
- Part of the variance drop comes from lowering the top. Mean average test accuracy is 71.2% at q = 0, 66.5% for step_only and 60.2% at q = 1. On each of the 5 seeds q = 1 scores below q = 0, by 5.8 to 17.3 points. Mean best 10% accuracy falls from 99.5% at q = 0 to 91.1% at q = 1. Between 35 and 55 of 100 devices lose accuracy against q = 0 at q = 1.

## What failed

- The baseline did not reproduce the paper's Table 1 Synthetic row. On the development seed at 2,000 rounds, worst 10% test accuracy was 0.0% at both q = 0 and q = 1 (paper: 18.8% and 31.1%). The average accuracy cost of q = 1 was 9.2 points (66.0% against 56.8%), against 1.8 in the paper. Only the variance ordering reproduced (1402 against 961; paper 724 against 472). For this reason the primary endpoint moved from worst 10% accuracy to variance before the seal.
- The 95% interval half-width for D came out at 122.7, wider than the 91 planned. The planning bound for the between-seed sd was 73.3 and the observed sd was 98.8. The interval still excludes 0, so the directional call stands. The tie band of plus or minus 100 could not have been met at this width.

## Limits

- The result covers only this NumPy reimplementation on regenerated Synthetic data. The upstream generator sets no seed, so these are not the authors' datasets. The development seed has 35,621 samples against the paper's 12,697.
- 2,000 rounds is 10% of the paper's 20,000, and the models are far from converged (q = 0 average 71.2% here, against 80.8% in the paper).
- Like the upstream code, training uses cross entropy only. The upstream mclr model builds an L2 term but never adds it to the loss.
- No claim is made about the released TensorFlow code, the authors' data or the full 20,000-round setting. The paper does not test this ablation, so this result does not contradict it.

## Checks

- An independent validator recomputed the endpoint from the 15 arm files and receipts: 150 of 150 checks passed and 6 of 6 planted corruptions were rejected. Its interval differs from the analysis script's by at most 0.003 (t value rounding).
- A clean rerun of seed 1 (all 3 arms, new directory) matched 339 of 339 values within 1e-9.

## Unrun

- Clean rerun of seeds 2 to 5 (the protocol does not require it): `cd <workspace>/toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 ./.venv/bin/python -B ./scripts/run_extension.py rerun-seeds2to5 2 3 4 5`
- The released TensorFlow 1.10 trainer: no arm64 wheel exists, so it cannot run on this machine.
- A 20,000-round baseline on the authors' data copy.
