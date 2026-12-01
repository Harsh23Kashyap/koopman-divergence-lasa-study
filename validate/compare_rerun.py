"""Compare results/rerun/ against results/extension/ by the PROTOCOL.md rerun tolerance.

Rule (PROTOCOL.md "Rerun tolerance"): SEA within 5% and mean div(F) within 0.05 of the
first run. Exact-match status of every other numeric field is reported alongside.
Writes results/rerun.json (refuses to overwrite). Optional arguments: the rerun directory
under results/ (default rerun) and the output path under results/ (default rerun.json).
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = sys.argv[1] if len(sys.argv) > 1 else "rerun"
OUT_NAME = sys.argv[2] if len(sys.argv) > 2 else "rerun.json"
A, B = os.path.join(PKG, "results", "extension"), os.path.join(PKG, "results", RUN)
COHORT = ("double_bended_line", "leaf1", "leaf2", "angle", "c", "g", "heee", "j", "j2", "khamesh", "line", "l")
FIELDS = ["sea_mean", "dtwd_mean", "sea", "dtwd", "final_dist_to_goal", "mean_div_displacement",
          "mean_abs_div_displacement", "shape", "variant", "seed", "epochs"]


def main():
    diffs, exact, n = [], 0, 0
    for s in COHORT:
        for v in ("code", "paper"):
            name = f"{s}-{v}-seed0.json"
            a = json.load(open(os.path.join(A, name)))
            pb = os.path.join(B, name)
            if not os.path.exists(pb):
                diffs.append({"run": name, "problem": "rerun output missing"})
                continue
            b = json.load(open(pb))
            n += 1
            rel = abs(b["sea_mean"] - a["sea_mean"]) / a["sea_mean"]
            ddiv = abs(b["mean_div_displacement"] - a["mean_div_displacement"])
            same = all(a[f] == b[f] for f in FIELDS)
            exact += same
            if rel > 0.05 or ddiv > 0.05:
                diffs.append({"run": name, "sea_rel_diff": rel, "div_abs_diff": ddiv,
                              "sea_first": a["sea_mean"], "sea_rerun": b["sea_mean"]})
            elif not same:
                diffs.append({"run": name, "within_tolerance": True, "sea_rel_diff": rel, "div_abs_diff": ddiv})
    matched = n == 24 and not any("within_tolerance" not in d for d in diffs)
    out = {"label": "clean rerun",
           "environment": "same locked venv environment/.venv (uv.lock, Python 3.11.15), no rebuild; python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, fresh PYTHONPYCACHEPREFIX, TORCH_HOME, XDG_CACHE_HOME, MPLCONFIGDIR",
           "commands": ["cd toolkit && python3 -m prt heavy -- python3 ../projects/study-015/validate/rerun_all.py 6",
                        f"python3 validate/compare_rerun.py {RUN} {OUT_NAME}"],
           "rerun_dir": f"results/{RUN}",
           "runs_compared": n, "runs_expected": 24, "runs_exact_match": exact,
           "compared": FIELDS, "excluded_fields": ["seconds"],
           "tolerances": {"sea_mean": "relative 0.05", "mean_div_displacement": "absolute 0.05"},
           "matched": matched, "differences": diffs}
    with open(os.path.join(PKG, "results", OUT_NAME), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"matched": matched, "compared": n, "exact": exact, "differences": len(diffs)}))


if __name__ == "__main__":
    main()
