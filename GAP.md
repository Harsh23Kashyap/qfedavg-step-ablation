# Gap: q-FFL on Synthetic

## Demonstrated

Li, Sanjabi, Beirami and Smith (ICLR 2020) propose q-FFL, which reweights each device's loss by F_k^q, and q-FedAvg, which adds a step length 1 / sum_k h_k built from a local Lipschitz estimate (Lemma 3). On Synthetic (1, 1), 100 devices, multinomial logistic regression, 20,000 rounds, 5 partitions, q = 1 against q = 0 raises worst 10% test accuracy from 18.8 to 31.1 and cuts device accuracy variance from 724 to 472, for a 1.8-point drop in average accuracy (Table 1). The assumptions are a convex model, devices drawn with weights proportional to data size, and q tuned on validation.

## Reproducible here

The released code needs TensorFlow 1.10, which has no arm64 wheel, so q-FedAvg is reimplemented in NumPy (src/qffl.py) and the data regenerated with seeds. At 2,000 rounds on one development dataset the variance ordering reproduces (1402 to 961, 31.5% lower) and the worst 10% ordering does not (0.0 in both arms; BASELINE_FIDELITY.md). One run of both arms costs about 108 s, so 3 arms on 5 datasets fit in about 15 minutes.

## Weakness

q-FedAvg changes two things at once relative to FedAvg: the per-device weight F_k^q and the server step length sum_k F_k^q / sum_k h_k. The paper credits the fairness gain to the objective (the reweighting) but runs no arm that keeps the q = 1 step length with uniform weights, so the two causes are not separated. On our development slice the variance fall came with a 9.7-point drop in best 10% accuracy, which a shorter effective step could also produce.

## Prior work

In the paper itself, Section 4.3 compares q-FFL against uniform device sampling and against AFL, and Lemma 3 motivates the step length, but neither separates weighting from step length. Later work was not searched at quick depth. The closest work met in the reading is Agnostic Federated Learning (Mohri, Sivek and Suresh, ICML 2019), which the paper treats as the q to infinity limit; it changes the weighting and is not a step-length ablation.

## Outcomes

- Useful: the step-length-only arm leaves variance near q = 0 while q = 1 lowers it (weighting is the mechanism), or the step-length-only arm matches q = 1 (step length carries the effect). Either result separates the two causes on 5 datasets.
- Tie: the step-length-only arm sits within the equivalence margin of q = 1 and of q = 0 at once, so this cohort cannot tell them apart.
- Failure: q = 1 does not lower variance against q = 0 on the evaluation cohort, so there is no effect to attribute; reported as a non-reproduction at this scale.
