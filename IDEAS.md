# Ideas

## Candidates

1. Step-length ablation: keep q-FedAvg's q = 1 step multiplier (sum_k F_k^q / sum_k h_k) but give every sampled device equal weight. Separates the reweighting from the adaptive step. Cost: one extra arm, about 55 s per dataset.
2. Levelling-down check: measure how much of the variance fall comes from devices that lose accuracy (best 10% fell 9.7 points on the development slice) against devices that gain. Cost: analysis only, no new runs.
3. Sampling interaction: repeat q = 0 and q = 1 under uniform device sampling (upstream mode 1) to see whether size-weighted sampling hides small devices from the reweighting. Cost: two extra arms.
4. Convergence scale: rerun q = 0 and q = 1 at 20,000 rounds on the authors' Drive data to test whether the worst 10% gap appears with full training. Cost: about 13 minutes per run, 2 hours for 5 partitions.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Agnostic Federated Learning (Mohri, Sivek and Suresh, ICML 2019), which the q-FFL paper presents as its q to infinity limit; the q-FFL paper's own Section 4.3 compares sampling schemes but has no step-length-only arm. Whether a later paper runs this ablation is unknown.

## Chosen hypothesis

Candidate 1, with candidate 2 as a secondary measure. Hypothesis: q-FFL's variance reduction on Synthetic comes from the loss weighting F_k^q, not from the step length. Mechanism: at q = 1 a sampled device's share of the update is proportional to its current loss, so high-loss devices pull the global model toward them; the step-only arm has the same step length each round but no such pull. Outcomes that can be told apart, on device accuracy variance paired by dataset:

- Weighting carries it: step-only variance exceeds q = 1 variance by more than the 100 pct squared margin, and stays close to q = 0.
- Step length carries it: step-only variance is within 100 pct squared of q = 1.
- Mixed: step-only sits between, outside the margin of both.
- No effect: q = 1 is not below q = 0, so nothing is attributed.
