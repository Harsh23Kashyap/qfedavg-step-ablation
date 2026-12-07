"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


ARMS = ("q0", "step_only", "q1")
METRICS = ("variance_pct2", "average_pct", "worst10_pct", "best10_pct")


def study_fields():
    """Per-seed arm results from the validated extension run, plus the analysis summary."""
    analysis = json.load(open(os.path.join(PKG, "results", "extension-analysis.json")))
    seeds = []
    for row in analysis["per_seed"]:
        arms = {}
        for arm in ARMS:
            run = json.load(open(os.path.join(PKG, "results", "extension", f"seed{row['seed']}_{arm}.json")))
            assert run["seed"] == row["seed"] and run["rounds"] == 2000
            arms[arm] = {m: run["test"][m] for m in METRICS}
            arms[arm]["high_loss_share"] = run["high_loss_share"]
            arms[arm]["device_acc"] = run["test"]["device_acc"]
        seeds.append({"seed": row["seed"], "D": row["D"], "q0_minus_q1": row["q0_minus_q1"], "arms": arms})
    return {"rounds": 2000, "arms": list(ARMS), "seeds": seeds,
            "D": analysis["D"], "precondition_q0_minus_q1": analysis["precondition_q0_minus_q1"]}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data.update(study_fields())
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
