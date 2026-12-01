"""Primary endpoint from PROTOCOL.md: paired t interval on d = ln(SEA_paper / SEA_code) over the 12 cohort shapes.

Reads results/extension/*.json and writes results/extension-endpoint.json (refuses to overwrite).
results/extension-primary.json is a partial first attempt that crashed on a numpy bool; kept, not used.
"""
import json
import math
import os
import sys

from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
from prt import integrity  # noqa: E402
from run_extension import COHORT, OUT  # noqa: E402

MARGIN = 0.15
SD_LIMIT = 0.26
SIGN_FLOOR = 10
MECH_FLOOR = 9
MECH_SPLIT = -0.5
GOAL_UNITS = 5.0


def load(shape, variant):
    path = os.path.join(OUT, f"{shape}-{variant}-seed0.json")
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


def interval(values):
    n = len(values)
    mean = sum(values) / n
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1))
    half = float(stats.t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
    return mean, sd, mean - half, mean + half


def main():
    rows, failed = [], []
    for shape in COHORT:
        code, paper = load(shape, "code"), load(shape, "paper")
        if code is None or paper is None:
            failed.append(shape)
            continue
        rows.append({
            "shape": shape,
            "sea_code": code["sea_mean"], "sea_paper": paper["sea_mean"],
            "d_sea": math.log(paper["sea_mean"] / code["sea_mean"]),
            "d_dtwd": math.log(paper["dtwd_mean"] / code["dtwd_mean"]),
            "div_code": code["mean_div_displacement"], "div_paper": paper["mean_div_displacement"],
            "absdiv_code": code["mean_abs_div_displacement"], "absdiv_paper": paper["mean_abs_div_displacement"],
            "all_within_5_code": max(code["final_dist_to_goal"]) <= GOAL_UNITS,
            "all_within_5_paper": max(paper["final_dist_to_goal"]) <= GOAL_UNITS,
            "seconds_code": code["seconds"], "seconds_paper": paper["seconds"],
        })
    d = [r["d_sea"] for r in rows]
    mean, sd, lo, hi = interval(d)
    dt_mean, dt_sd, dt_lo, dt_hi = interval([r["d_dtwd"] for r in rows])
    positive = sum(1 for v in d if v > 0)
    negative = sum(1 for v in d if v < 0)
    mech = sum(1 for r in rows if r["div_code"] < MECH_SPLIT and r["div_paper"] > MECH_SPLIT)
    failed_runs = 2 * len(failed)

    reasons = []
    if mech < MECH_FLOOR:
        reasons.append(f"mechanism check separated {mech} of 12 shapes, floor {MECH_FLOOR}")
    if sd > SD_LIMIT:
        reasons.append(f"SD of d {sd:.3f} exceeds {SD_LIMIT}")
    if failed_runs > 3:
        reasons.append(f"{failed_runs} of 24 runs failed")
    if reasons:
        verdict = "inconclusive"
    elif lo > MARGIN:
        verdict = "H1 target met"
    elif hi < -MARGIN:
        verdict = "evidence against H1"
    elif lo >= -MARGIN and hi <= MARGIN:
        verdict = "tie within margin"
    else:
        verdict = "inconclusive"
        reasons.append("interval crosses a margin edge")
    consistent = max(positive, negative) >= SIGN_FLOOR

    out = {
        "endpoint": "mean of ln(SEA_paper / SEA_code) over shapes, 95% t interval",
        "n_shapes": len(rows), "failed_shapes": failed,
        "mean_d": mean, "sd_d": sd, "ci95": [lo, hi], "target_lower_bound": MARGIN,
        "target_met": lo > MARGIN, "verdict": verdict, "inconclusive_reasons": reasons,
        "sign_count": {"positive": positive, "negative": negative, "of": len(rows), "consistent": consistent},
        "mechanism_check": {"separated": mech, "of": len(rows), "floor": MECH_FLOOR, "passed": mech >= MECH_FLOOR},
        "secondary": {
            "dtwd_log_ratio": {"mean": dt_mean, "sd": dt_sd, "ci95": [dt_lo, dt_hi]},
            "shapes_all_rollouts_within_5_units": {
                "code": sum(r["all_within_5_code"] for r in rows),
                "paper": sum(r["all_within_5_paper"] for r in rows), "of": len(rows)},
            "mean_abs_div_displacement": {
                "code": sum(r["absdiv_code"] for r in rows) / len(rows),
                "paper": sum(r["absdiv_paper"] for r in rows) / len(rows)},
            "wall_seconds_total": sum(r["seconds_code"] + r["seconds_paper"] for r in rows),
        },
        "per_shape": rows,
    }
    with integrity.open_new(os.path.join(PKG, "results", "extension-endpoint.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ("mean_d", "sd_d", "ci95", "verdict", "inconclusive_reasons",
                                          "sign_count", "mechanism_check")}, indent=1))
    print(json.dumps(out["secondary"], indent=1))


if __name__ == "__main__":
    main()
