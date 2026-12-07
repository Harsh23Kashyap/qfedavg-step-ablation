"""Development-slice baseline: q = 0 and q = 1 on one data seed. Writes results/baseline/ and refuses to overwrite."""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, "../../toolkit")

import qffl  # noqa: E402
from prt import integrity  # noqa: E402


def main(seed, rounds, out_name):
    out = os.path.join(ROOT, "results", "baseline", out_name)
    rows = {}
    for q in (0.0, 1.0):
        t0 = time.time()
        params, devices, _ = qffl.train(seed, q, rounds)
        m = qffl.evaluate(params, devices, "te")
        m["seconds"] = round(time.time() - t0, 1)
        rows[f"q={q:g}"] = m
        print(f"q={q:g} avg {m['average_pct']:.1f} worst10 {m['worst10_pct']:.1f} "
              f"best10 {m['best10_pct']:.1f} var {m['variance_pct2']:.0f} sec {m['seconds']}", flush=True)
    with integrity.open_new(out) as f:
        json.dump({"seed": seed, "rounds": rounds, "results": rows}, f, indent=1)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
