"""One arm on one data seed. Writes metrics plus a per-round weight trace to a new file."""
import json
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, "../../toolkit")

import qffl  # noqa: E402
from prt import integrity  # noqa: E402


def high_loss_share(trace):
    """Mean share of each round's total weight that goes to the 5 highest-loss sampled devices (0.5 when uniform)."""
    shares = []
    for r in trace:
        loss, w = np.asarray(r["loss"]), np.asarray(r["weight"])
        top = np.argsort(loss)[-len(loss) // 2:]
        shares.append(float(w[top].sum() / w.sum()))
    return float(np.mean(shares))


def main(seed, q, mode, rounds, out):
    if os.path.exists(out):
        raise SystemExit(f"{out} exists, refusing to overwrite")
    t0 = time.time()
    params, devices, trace = qffl.train(seed, q, rounds, mode=mode, trace_every=10)
    test = qffl.evaluate(params, devices, "te")
    train = qffl.evaluate(params, devices, "tr")
    rec = {"seed": seed, "q": q, "mode": mode, "rounds": rounds, "seconds": round(time.time() - t0, 1),
           "test": test, "train": {k: v for k, v in train.items() if k != "device_acc"},
           "high_loss_share": high_loss_share(trace)}
    with integrity.open_new(out) as f:
        json.dump(rec, f)
    print(json.dumps({k: rec[k] for k in ("seed", "q", "mode", "seconds", "high_loss_share")}))


if __name__ == "__main__":
    main(int(sys.argv[1]), float(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5])
