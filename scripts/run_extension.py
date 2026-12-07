"""Sealed extension runner: 3 arms on evaluation data seeds 1 to 5, 2,000 rounds each.

Usage: run_extension.py <out_dir_name> [seed ...]
Refuses to start if the seal is broken or the output directory already exists.
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, "../../toolkit")

from prt import integrity  # noqa: E402

ARMS = (("q0", 0.0, "qffl"), ("q1", 1.0, "qffl"), ("step_only", 1.0, "step_only"))
EVAL_SEEDS = (1, 2, 3, 4, 5)
ROUNDS = 2000
PYTHON = os.path.join(ROOT, ".venv", "bin", "python")
WORKER = os.path.join(ROOT, "scripts", "extension_worker.py")


def check_ready(root, out_dir):
    problems = integrity.check_seal(root)
    if problems:
        raise SystemExit(f"seal broken, refusing to run: {problems}")
    if os.path.exists(out_dir):
        raise SystemExit(f"{out_dir} exists, refusing to overwrite")


def main(out_name, seeds):
    out_dir = os.path.join(ROOT, "results", out_name)
    check_ready(ROOT, out_dir)
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    for seed in seeds:
        for arm, q, mode in ARMS:
            stem = os.path.join(out_dir, f"seed{seed}_{arm}")
            integrity.append_progress(progress, {"t": time.time(), "seed": seed, "arm": arm, "event": "start"})
            rec = integrity.run_with_receipt(
                [PYTHON, WORKER, str(seed), str(q), mode, str(ROUNDS), stem + ".json"],
                stem + ".receipt.json.gz", cwd=ROOT, timeout=900)
            integrity.append_progress(progress, {"t": time.time(), "seed": seed, "arm": arm, "event": "end",
                                                 "returncode": rec["returncode"], "seconds": rec["seconds"]})


if __name__ == "__main__":
    name = sys.argv[1]
    chosen = tuple(int(s) for s in sys.argv[2:]) or EVAL_SEEDS
    if 0 in chosen:
        raise SystemExit("data seed 0 is the development slice and is not part of the evaluation cohort")
    main(name, chosen)
