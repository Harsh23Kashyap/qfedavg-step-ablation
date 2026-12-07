"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    analysis = json.load(open(os.path.join(PKG, "results", "extension-analysis.json")))
    for key in ("D", "precondition_q0_minus_q1"):
        if data.get(key) != analysis[key]:
            problems.append(f"{key} differs from extension-analysis.json")
    if data.get("rounds") != 2000 or data.get("arms") != ["q0", "step_only", "q1"]:
        problems.append("rounds or arms differ")
    by_seed = {r["seed"]: r for r in analysis["per_seed"]}
    if sorted(s["seed"] for s in data["seeds"]) != sorted(by_seed):
        problems.append("seed list differs")
    for s in data["seeds"]:
        row = by_seed.get(s["seed"], {})
        if s["D"] != row.get("D") or s["q0_minus_q1"] != row.get("q0_minus_q1"):
            problems.append(f"seed {s['seed']} D differs")
        for arm, vals in s["arms"].items():
            run = json.load(open(os.path.join(PKG, "results", "extension", f"seed{s['seed']}_{arm}.json")))
            for m in ("variance_pct2", "average_pct", "worst10_pct", "best10_pct"):
                if vals[m] != run["test"][m]:
                    problems.append(f"seed {s['seed']} {arm} {m} differs")
            if vals["high_loss_share"] != run["high_loss_share"] or vals["device_acc"] != run["test"]["device_acc"]:
                problems.append(f"seed {s['seed']} {arm} device values differ")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
