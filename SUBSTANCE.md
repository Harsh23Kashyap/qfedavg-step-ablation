# Substance

## What an expert learns

On regenerated Synthetic (1, 1) data at 2,000 rounds, removing the loss weighting from q-FedAvg while keeping its adaptive step length gives back 300.5 of the 431.4 percent squared variance drop (means over 5 seeds), so the weighting does most of the work and the step length the rest.

## Strongest objection

The setup is far from the paper's: 2,000 of 20,000 rounds, models not converged (q = 0 average 71.2% against 80.8%), regenerated data that is not the authors' copy, and a baseline that missed the paper's worst 10% gain. The split between weighting and step length could change once training converges, since the step multiplier's effect may shrink or grow as losses fall. A 20,000-round run on the authors' data is unrun.

## Auditor verdict

Accept. All 9 claims in claims.json trace to saved outputs and recompute from them (see AUDIT.md). The result is narrow, scaled to 2,000 of 20,000 rounds on regenerated data, and the package says so in C7, C9 and the objection above; it is not thin, because the primary endpoint has n = 5 seeds, an interval that excludes zero, an independent validator and a matching clean rerun.
