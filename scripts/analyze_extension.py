"""Primary and secondary analysis of a finished extension run, as PROTOCOL.md defines it.

Usage: analyze_extension.py <run_dir_name> <out_file_name>
"""
import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")

from prt import integrity  # noqa: E402

SEEDS = (1, 2, 3, 4, 5)
ARMS = ("q0", "q1", "step_only")
# Two-sided 95% t critical values; no scipy in the sealed environment.
T975 = {1: 12.7062, 2: 4.3027, 3: 3.1824, 4: 2.7764}
MARGIN = 100.0


def t_interval(x):
    x = np.asarray(x, dtype=float)
    n = len(x)
    mean = float(x.mean())
    sd = float(x.std(ddof=1))
    half = T975[n - 1] * sd / math.sqrt(n)
    return {"n": n, "mean": mean, "sd": sd, "ci95": [mean - half, mean + half]}


def main(run_name, out_name):
    run = os.path.join(ROOT, "results", run_name)
    data = {s: {a: json.load(open(os.path.join(run, f"seed{s}_{a}.json"))) for a in ARMS} for s in SEEDS}
    var = {s: {a: data[s][a]["test"]["variance_pct2"] for a in ARMS} for s in SEEDS}
    d = [var[s]["step_only"] - var[s]["q1"] for s in SEEDS]
    pre = [var[s]["q0"] - var[s]["q1"] for s in SEEDS]
    d_ci, pre_ci = t_interval(d), t_interval(pre)
    lo, hi = d_ci["ci95"]
    positive = sum(x > 0 for x in d)
    same_sign = max(positive, len(d) - positive)

    if pre_ci["ci95"][0] <= 0:
        verdict = "no effect to attribute (precondition failed); D descriptive only"
    elif lo > 0 and same_sign >= 4:
        verdict = "hypothesis supported: weighting carries the effect"
    elif lo > -MARGIN and hi < MARGIN and abs(d_ci["mean"]) < MARGIN:
        verdict = "tie within margin: step length carries the effect"
    elif lo <= 0 <= hi:
        verdict = "inconclusive"
    else:
        verdict = "target missed: D interval excludes 0 on the negative side or the sign floor fails"

    per_seed = []
    for s in SEEDS:
        q0_dev = np.asarray(data[s]["q0"]["test"]["device_acc"])
        row = {"seed": s, "D": var[s]["step_only"] - var[s]["q1"], "q0_minus_q1": var[s]["q0"] - var[s]["q1"]}
        for a in ARMS:
            t = data[s][a]["test"]
            row[a] = {"variance_pct2": t["variance_pct2"], "average_pct": t["average_pct"],
                      "worst10_pct": t["worst10_pct"], "best10_pct": t["best10_pct"],
                      "train_variance_pct2": data[s][a]["train"]["variance_pct2"],
                      "high_loss_share": data[s][a]["high_loss_share"],
                      "devices_below_q0": int((np.asarray(t["device_acc"]) < q0_dev).sum()),
                      "seconds": data[s][a]["seconds"]}
        per_seed.append(row)

    out = {"run": f"results/{run_name}", "endpoint": "D = variance(step_only) - variance(q1), test, round 2000",
           "D": d_ci, "precondition_q0_minus_q1": pre_ci, "seeds_with_same_sign": f"{same_sign} of {len(d)}",
           "seeds_with_D_positive": f"{positive} of {len(d)}", "verdict": verdict,
           "mechanism_q1_high_loss_share": t_interval([r["q1"]["high_loss_share"] for r in per_seed]),
           "per_seed": per_seed}
    with integrity.open_new(os.path.join(ROOT, "results", out_name)) as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ("D", "precondition_q0_minus_q1", "seeds_with_same_sign", "verdict")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
