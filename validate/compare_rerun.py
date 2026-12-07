"""Compare the clean rerun of seed 1 (results/rerun-seed1) with results/extension, field by field.

PROTOCOL.md Rerun tolerance: every metric within 1e-9. Wall-clock fields are excluded.
Usage: python3 validate/compare_rerun.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIG, NEW = "results/extension", "results/rerun-seed1"
ARMS = ("q0", "q1", "step_only")
TOL = 1e-9
EXCLUDED = ("seconds",)

COMMAND = ("cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
           "PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "
           "./.venv/bin/python -B "
           "./scripts/run_extension.py rerun-seed1 1")


def flatten(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from flatten(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from flatten(v, f"{prefix}[{i}]")
    else:
        yield prefix, obj


def main():
    compared, differences, n_values = [], [], 0
    for arm in ARMS:
        name = f"seed1_{arm}.json"
        with open(os.path.join(ROOT, ORIG, name)) as f:
            a = dict(flatten(json.load(f)))
        with open(os.path.join(ROOT, NEW, name)) as f:
            b = dict(flatten(json.load(f)))
        if set(a) != set(b):
            differences.append({"file": name, "field": "keys", "detail": sorted(set(a) ^ set(b))})
        for key in sorted(set(a) & set(b)):
            if key.split(".")[-1] in EXCLUDED:
                continue
            n_values += 1
            x, y = a[key], b[key]
            if isinstance(x, float) or isinstance(y, float):
                ok = abs(float(x) - float(y)) <= TOL
            else:
                ok = x == y
            if not ok:
                differences.append({"file": name, "field": key, "original": x, "rerun": y})
        compared.append(f"{ORIG}/{name} vs {NEW}/{name}: all fields except seconds")
    with open(os.path.join(ROOT, NEW, "progress.jsonl")) as f:
        ends = [json.loads(line) for line in f if '"end"' in line]
    rc_ok = len(ends) == 3 and all(e.get("returncode") == 0 for e in ends)
    if not rc_ok:
        differences.append({"file": "progress.jsonl", "field": "returncode", "detail": ends})
    rec = {"label": "clean rerun",
           "environment": "same locked .venv (uv.lock, CPython 3.13.14, numpy 2.3.5), no new environment build; "
                          "bytecode off (PYTHONDONTWRITEBYTECODE=1, python -B), user site off (PYTHONNOUSERSITE=1); "
                          "the code keeps no data or result cache, data is regenerated from the seed",
           "commands": [COMMAND],
           "scope": "data seed 1, all 3 arms (methods q1 and step_only, control q0), new directory " + NEW,
           "compared": compared, "values_compared": n_values, "excluded_fields": list(EXCLUDED),
           "tolerances": {"all numeric fields": f"absolute {TOL} (PROTOCOL.md Rerun tolerance)", "other fields": "exact"},
           "matched": not differences, "differences": differences,
           "not_rerun": "seeds 2 to 5; PROTOCOL.md specifies a one-seed clean rerun"}
    with open(os.path.join(ROOT, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched {rec['matched']}; {n_values} values compared over 3 files; {len(differences)} differences")


if __name__ == "__main__":
    main()
