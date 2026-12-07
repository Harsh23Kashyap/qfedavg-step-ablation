"""Check an exported comparison card against the site's data.json. Exit 1 on any mismatch."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def load_data():
    for path in DATA_CANDIDATES:
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json found")


def check(card, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("card data_sha256 differs from data.json")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= ids:
        problems.append("claim ids missing or unknown")
    seed = next((s for s in data["seeds"] if s["seed"] == card.get("seed")), None)
    if seed is None:
        return problems + ["seed not in data.json"]
    a, b, d = card.get("arm_a"), card.get("arm_b"), card.get("device")
    if a not in seed["arms"] or b not in seed["arms"] or a == b:
        return problems + ["arms invalid"]
    n = len(seed["arms"][a]["device_acc"])
    if not isinstance(d, int) or not 0 <= d < n:
        return problems + ["device out of range"]
    if card.get("rounds") != data["rounds"]:
        problems.append("rounds differ")
    for arm in (a, b):
        if abs(card["device_acc"][arm] - seed["arms"][arm]["device_acc"][d]) > 1e-12:
            problems.append(f"device accuracy for {arm} differs")
        if abs(card["variance_pct2"][arm] - seed["arms"][arm]["variance_pct2"]) > 1e-9:
            problems.append(f"variance for {arm} differs")
    xa, xb = seed["arms"][a]["device_acc"], seed["arms"][b]["device_acc"]
    higher = sum(1 for i in range(n) if xa[i] > xb[i] + 1e-12)
    lower = sum(1 for i in range(n) if xa[i] < xb[i] - 1e-12)
    if (card.get("devices_higher"), card.get("devices_lower"), card.get("devices_unchanged")) != (higher, lower, n - higher - lower):
        problems.append("device counts differ from a recount")
    if abs(card.get("seed_gap_D", float("nan")) - seed["D"]) > 1e-9:
        problems.append("seed gap D differs")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: check_export.py <card.json>")
    card = json.load(open(sys.argv[1]))
    problems = check(card, load_data())
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
