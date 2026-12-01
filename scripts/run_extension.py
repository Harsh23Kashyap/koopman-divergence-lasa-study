"""Sealed extension runner: code versus paper divergence loss on the evaluation cohort.

Refuses to start if the seal in results/freeze.json does not match, and never overwrites a result.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
DEV_SHAPES = ("bended_line",)
# Fixed rule: the 3 other Fig. 4 shapes, then the first 9 remaining shapes in upstream generate_lasa_data.py order.
COHORT = ("double_bended_line", "leaf1", "leaf2", "angle", "c", "g", "heee", "j", "j2", "khamesh", "line", "l")
VARIANTS = ("code", "paper")
SEEDS = (0,)
OUT = os.path.join(PKG, "results", "extension")


def jobs():
    return [(s, v, k) for s in COHORT for k in SEEDS for v in VARIANTS]


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    os.makedirs(os.path.join(OUT, "receipts"), exist_ok=True)
    for shape, variant, seed in jobs():
        name = f"{shape}-{variant}-seed{seed}"
        result_path = os.path.join(OUT, name + ".json")
        receipt_path = os.path.join(OUT, "receipts", name + ".json.gz")
        if os.path.exists(result_path) or os.path.exists(receipt_path):
            print(f"skip existing {name}", flush=True)
            continue
        rec = integrity.run_with_receipt([PY, os.path.join(PKG, "scripts", "run_one.py"), shape, variant, str(seed)],
                                         receipt_path, cwd=PKG, timeout=1800)
        status = {"job": name, "returncode": rec["returncode"], "timed_out": rec["timed_out"], "seconds": rec["seconds"]}
        if rec["returncode"] == 0:
            with integrity.open_new(result_path) as f:
                f.write(rec["stdout"].strip().splitlines()[-1] + "\n")
        integrity.append_progress(os.path.join(OUT, "progress.jsonl"), status)
        print(json.dumps(status), flush=True)


if __name__ == "__main__":
    main()
