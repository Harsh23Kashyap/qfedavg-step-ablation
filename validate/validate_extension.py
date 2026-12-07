"""Independent validator for results/extension and results/extension-analysis.json.

Recomputes every metric from the per-device test accuracies, using the paper's definitions
(device accuracy variance, average, worst and best 10% of devices), then the primary endpoint
D = variance(step_only) - variance(q1) and its 95% t interval over the 5 evaluation seeds.
Reads raw JSON only; imports nothing from src/ or scripts/.

Usage: python3 validate/validate_extension.py [out.json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "results/extension"
ANALYSIS = "results/extension-analysis.json"
SEEDS = (1, 2, 3, 4, 5)
ARMS = {"q0": (0.0, "qffl"), "q1": (1.0, "qffl"), "step_only": (1.0, "step_only")}
N_DEVICES = 100
ROUNDS = 2000
T975_DF4 = 2.7764451051977987
TOL = 1e-9
CI_TOL = 1e-4


def sha256(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_json(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return json.load(f)


def load_inputs():
    arms, receipts, hashes = {}, {}, {}
    for seed in SEEDS:
        for arm in ARMS:
            rel = f"{RUN}/seed{seed}_{arm}.json"
            arms[(seed, arm)] = load_json(rel)
            hashes[rel] = sha256(rel)
            rrel = f"{RUN}/seed{seed}_{arm}.receipt.json.gz"
            with gzip.open(os.path.join(ROOT, rrel)) as f:
                receipts[(seed, arm)] = json.load(f)
            hashes[rrel] = sha256(rrel)
    with open(os.path.join(ROOT, RUN, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    hashes[f"{RUN}/progress.jsonl"] = sha256(f"{RUN}/progress.jsonl")
    hashes[ANALYSIS] = sha256(ANALYSIS)
    hashes["results/freeze.json"] = sha256("results/freeze.json")
    return {"arms": arms, "receipts": receipts, "progress": progress,
            "analysis": load_json(ANALYSIS), "freeze": load_json("results/freeze.json")}, hashes


def pop_var(xs):
    m = sum(xs) / len(xs)
    return sum((x - m) ** 2 for x in xs) / len(xs)


def metrics(device_acc):
    pct = sorted(100.0 * a for a in device_acc)
    k = len(pct) // 10
    return {"variance_pct2": pop_var(pct),
            "worst10_pct": sum(pct[:k]) / k, "best10_pct": sum(pct[-k:]) / k}


def t_summary(xs):
    m, sd = statistics.mean(xs), statistics.stdev(xs)
    h = T975_DF4 * sd / math.sqrt(len(xs))
    return {"n": len(xs), "mean": m, "sd": sd, "ci95": [m - h, m + h]}


def close(a, b):
    return abs(a - b) <= TOL * max(1.0, abs(a), abs(b))


def validate(data):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    arms, receipts, progress, analysis = data["arms"], data["receipts"], data["progress"], data["analysis"]

    check("file count", len(arms) == len(SEEDS) * len(ARMS) and len(receipts) == len(arms),
          f"{len(arms)} arm files, {len(receipts)} receipts, expected {len(SEEDS) * len(ARMS)}")

    rec = {}
    for (seed, arm), d in arms.items():
        q, mode = ARMS[arm]
        tag = f"seed{seed}_{arm}"
        check(f"{tag} identity", d.get("seed") == seed and d.get("q") == q and d.get("mode") == mode
              and d.get("rounds") == ROUNDS, f"seed {d.get('seed')} q {d.get('q')} mode {d.get('mode')} rounds {d.get('rounds')}")
        acc = d["test"]["device_acc"]
        check(f"{tag} device count", len(acc) == N_DEVICES, f"{len(acc)} of {N_DEVICES}")
        check(f"{tag} accuracy range", all(0.0 <= a <= 1.0 for a in acc), "every device accuracy in [0, 1]")
        m = metrics(acc)
        bad = [k for k in m if not close(m[k], d["test"][k])]
        check(f"{tag} test metrics recomputed", not bad, f"mismatched: {bad}" if bad else "3 of 3 match")
        avg = d["test"]["average_pct"]
        check(f"{tag} pooled average bound", 100.0 * min(acc) <= avg <= 100.0 * max(acc),
              f"pooled average {avg:.4f} lies inside the device range")
        rec[(seed, arm)] = m
        r = receipts[(seed, arm)]
        out = json.loads(r["stdout"].strip().splitlines()[-1]) if r.get("stdout") else {}
        check(f"{tag} receipt", str(r.get("returncode")) == "0"
              and out.get("seed") == seed and out.get("q") == q and out.get("mode") == mode
              and close(out.get("high_loss_share", float("nan")), d["high_loss_share"]),
              f"returncode {r.get('returncode')}, receipt stdout agrees with the arm file")
        expected_cmd = [str(seed), str(q), mode, str(ROUNDS), f"{tag}.json"]
        cmd = r.get("cmd")
        if isinstance(cmd, list):
            cmd_ok = [str(c) for c in cmd[2:6]] == expected_cmd[:4] and str(cmd[6]).endswith(expected_cmd[4])
        else:
            cmd_ok = all(f"'{x}'" in str(cmd) for x in expected_cmd[:4]) and expected_cmd[4] in str(cmd)
        check(f"{tag} receipt command", cmd_ok, "worker arguments match seed, q, mode, rounds and output name")
        if arm != "q1":
            check(f"{tag} uniform weight share", close(d["high_loss_share"], 0.5), f"{d['high_loss_share']}")

    starts = [p for p in progress if p.get("event") == "start"]
    ends = [p for p in progress if p.get("event") == "end"]
    pairs = sorted((p["seed"], p["arm"]) for p in ends)
    check("progress events", len(starts) == 15 and len(ends) == 15 and all(p.get("returncode") == 0 for p in ends)
          and pairs == sorted(arms), f"{len(starts)} start, {len(ends)} end, all return codes 0")

    D, pre, hls = [], [], []
    per_seed = {s["seed"]: s for s in analysis.get("per_seed", [])}
    check("analysis seed membership", sorted(per_seed) == list(SEEDS)
          and [s["seed"] for s in analysis["per_seed"]] == list(SEEDS), f"seeds {list(per_seed)}")
    for seed in SEEDS:
        d_seed = rec[(seed, "step_only")]["variance_pct2"] - rec[(seed, "q1")]["variance_pct2"]
        p_seed = rec[(seed, "q0")]["variance_pct2"] - rec[(seed, "q1")]["variance_pct2"]
        D.append(d_seed)
        pre.append(p_seed)
        hls.append(arms[(seed, "q1")]["high_loss_share"])
        a = per_seed.get(seed, {})
        check(f"seed{seed} D and precondition", close(d_seed, a.get("D", float("nan")))
              and close(p_seed, a.get("q0_minus_q1", float("nan"))), f"D {d_seed:.6f}, q0 minus q1 {p_seed:.6f}")
        base = arms[(seed, "q0")]["test"]["device_acc"]
        for arm in ARMS:
            below = sum(1 for x, y in zip(arms[(seed, arm)]["test"]["device_acc"], base) if x < y)
            ra = a.get(arm, {})
            ok = ra.get("devices_below_q0") == below and close(ra.get("variance_pct2", float("nan")),
                                                                  rec[(seed, arm)]["variance_pct2"])
            check(f"seed{seed} {arm} analysis row", ok, f"devices below q0 {below} of {N_DEVICES}")

    sD, sP, sH = t_summary(D), t_summary(pre), t_summary(hls)
    for name, got, key in (("primary endpoint D", sD, "D"), ("precondition", sP, "precondition_q0_minus_q1"),
                           ("mechanism high_loss_share", sH, "mechanism_q1_high_loss_share")):
        rep = analysis.get(key, {})
        ok = rep.get("n") == got["n"] and close(rep.get("mean", float("nan")), got["mean"]) \
            and close(rep.get("sd", float("nan")), got["sd"]) \
            and all(abs(x - y) <= CI_TOL * max(1.0, abs(y)) for x, y in zip(rep.get("ci95", [None, None]), got["ci95"]))
        diff = max(abs(x - y) for x, y in zip(rep.get("ci95", [0.0, 0.0]), got["ci95"]))
        check(f"{name} recomputed", ok, f"mean {got['mean']:.4f}, 95% t interval {got['ci95'][0]:.4f} to "
              f"{got['ci95'][1]:.4f}; largest bound difference from the report {diff:.2e}")
    pos = sum(1 for x in D if x > 0)
    check("sign counts", analysis.get("seeds_with_D_positive") == f"{pos} of 5", f"D positive on {pos} of 5")
    supported = sP["ci95"][0] > 0 and sD["ci95"][0] > 0 and max(pos, 5 - pos) >= 4
    check("verdict follows protocol rule", supported == analysis.get("verdict", "").startswith("hypothesis supported"),
          f"rule gives supported = {supported}")

    for f, h in data["freeze"]["files"].items():
        check(f"seal hash {f}", sha256(f) == h, "matches results/freeze.json")

    return checks, {"primary_endpoint": sD["mean"], "primary_ci95": sD["ci95"], "primary_sd": sD["sd"],
                    "D_per_seed": D, "precondition_mean": sP["mean"], "precondition_ci95": sP["ci95"],
                    "mechanism_mean": sH["mean"], "seeds_D_positive": pos}


def corruptions(data):
    def reorder(d):
        acc = d["arms"][(1, "q1")]["test"]["device_acc"]
        i = next(j for j in range(1, N_DEVICES) if acc[j] != acc[0])
        acc[0], acc[i] = acc[i], acc[0]

    def score_change(d):
        d["arms"][(2, "step_only")]["test"]["variance_pct2"] += 1.0

    def membership(d):
        d["arms"][(3, "q0")]["test"]["device_acc"].pop()

    def drop_seed(d):
        d["analysis"]["per_seed"] = d["analysis"]["per_seed"][:-1]

    def label_flip(d):
        a, b = d["arms"][(4, "q1")], d["arms"][(4, "step_only")]
        d["arms"][(4, "q1")], d["arms"][(4, "step_only")] = b, a

    def endpoint_change(d):
        d["analysis"]["D"]["mean"] += 0.001

    tests = []
    for name, fn in (("reorder two device accuracies in seed1 q1", reorder),
                     ("change a reported variance by 1.0 in seed2 step_only", score_change),
                     ("remove one device from seed3 q0", membership),
                     ("drop seed 5 from the analysis", drop_seed),
                     ("swap q1 and step_only labels on seed 4", label_flip),
                     ("change the reported mean D by 0.001", endpoint_change)):
        bad = copy.deepcopy(data)
        fn(bad)
        try:
            c, _ = validate(bad)
            rejected = not all(x["ok"] for x in c)
        except (KeyError, ValueError, TypeError, IndexError, StopIteration):
            rejected = True
        tests.append({"name": name, "rejected": rejected})
    return tests


def main(out_rel):
    data, hashes = load_inputs()
    checks, recomputed = validate(data)
    ctests = corruptions(data)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in ctests)
    rec = {"validator": "validate/validate_extension.py", "inputs": hashes, "passed": passed,
           "checks": checks, "corruption_tests": ctests, "recomputed": recomputed,
           "not_recomputed": ["train metrics: the arm files keep only train summaries, not per-device train accuracy",
                              "test average_pct: pooled over test points, and per-device test counts are not in the outputs; "
                              "only checked to lie inside the device accuracy range"],
           "tolerances": {"metrics": f"relative {TOL}", "ci95 bounds": f"relative {CI_TOL}: the analysis used t = 2.7764 "
                          f"(4 decimals) where this validator uses {T975_DF4}"}}
    out = os.path.join(ROOT, out_rel)
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    fails = [c["name"] for c in checks if not c["ok"]]
    print(f"passed {passed}; {len(checks) - len(fails)} of {len(checks)} checks ok; "
          f"{sum(t['rejected'] for t in ctests)} of {len(ctests)} corruptions rejected; failed: {fails}")
    print(f"D mean {recomputed['primary_endpoint']:.4f}, 95% interval {recomputed['primary_ci95']}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/extension-validation.json")
