"""Independent validator for the study-015 extension (stage 10).

Inputs: results/extension/*.json, their gzip receipts, results/extension-endpoint.json,
results/freeze.json and PROTOCOL.md. Imports no producer module (src/koopstudy.py,
scripts/*). Recomputes the primary endpoint and every reported count from the per-demo
lists, checks identities, cohort membership, seeds and hashes, then plants four
corruptions and confirms each one is rejected. Writes results/extension-validation.json.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(PKG, "results", "extension")
# From PROTOCOL.md "Evaluation cohort": 12 shapes, seed 0, bended_line excluded.
COHORT = ["double_bended_line", "leaf1", "leaf2", "angle", "c", "g", "heee", "j", "j2", "khamesh", "line", "l"]
DEV = {"bended_line"}
VARIANTS = ["code", "paper"]
T11 = 2.200985160082949  # two-sided 95% t quantile, 11 degrees of freedom
TOL = 1e-9


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load():
    recs, rcps = {}, {}
    for name in sorted(os.listdir(EXT)):
        if name.endswith(".json"):
            with open(os.path.join(EXT, name)) as f:
                recs[name[:-5]] = json.load(f)
    for name in sorted(os.listdir(os.path.join(EXT, "receipts"))):
        with gzip.open(os.path.join(EXT, "receipts", name), "rt") as f:
            rcps[name[:-8]] = json.load(f)
    with open(os.path.join(PKG, "results", "extension-endpoint.json")) as f:
        endpoint = json.load(f)
    return recs, rcps, endpoint


def tci(xs):
    m, s = statistics.mean(xs), statistics.stdev(xs)
    h = T11 * s / math.sqrt(len(xs))
    return m, s, [m - h, m + h]


def close(a, b, tol=TOL):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def validate(recs, rcps, endpoint):
    checks = []

    def ck(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected = {f"{s}-{v}-seed0" for s in COHORT for v in VARIANTS}
    ck("membership: exactly 24 records, 12 cohort shapes by 2 variants", set(recs) == expected,
       f"extra {sorted(set(recs) - expected)}, missing {sorted(expected - set(recs))}")
    ck("membership: no development shape in cohort", not any(r.get("shape") in DEV for r in recs.values()))
    ck("receipts: one per record", set(rcps) == set(recs), f"{len(rcps)} receipts for {len(recs)} records")

    ident_bad, rc_bad, fields_bad, mean_bad = [], [], [], []
    for key, r in recs.items():
        shape, variant, seed = key.rsplit("-", 2)
        if (r.get("shape"), r.get("variant"), "seed%d" % r.get("seed", -1), r.get("epochs")) != (shape, variant, seed, 225):
            fields_bad.append(key)
        rc = rcps.get(key)
        if rc is None or rc.get("returncode") != 0 or rc.get("timed_out"):
            rc_bad.append(key)
            continue
        if rc["cmd"][-3:] != [shape, variant, "0"]:
            fields_bad.append(key)
        if json.loads(rc["stdout"].strip().splitlines()[-1]) != r:
            ident_bad.append(key)
        if not (len(r["sea"]) == len(r["dtwd"]) == len(r["final_dist_to_goal"]) == 7):
            mean_bad.append(key)
        elif not (close(statistics.mean(r["sea"]), r["sea_mean"]) and close(statistics.mean(r["dtwd"]), r["dtwd_mean"])):
            mean_bad.append(key)
    ck("identity: record equals last stdout line of its receipt", not ident_bad, f"mismatched {ident_bad}")
    ck("receipts: exit 0, not timed out", not rc_bad, f"bad {rc_bad}")
    ck("labels: shape, variant, seed 0, 225 epochs match file name and receipt command", not fields_bad, f"bad {fields_bad}")
    ck("metric: sea_mean and dtwd_mean equal the mean of 7 per-demo values", not mean_bad, f"bad {mean_bad}")

    rec = {"per_shape": {}}
    try:
        d_sea, d_dtwd, sep, pos = [], [], 0, 0
        w5 = {"code": 0, "paper": 0}
        absdiv = {"code": [], "paper": []}
        for s in COHORT:
            c, p = recs[f"{s}-code-seed0"], recs[f"{s}-paper-seed0"]
            ds = math.log(statistics.mean(p["sea"]) / statistics.mean(c["sea"]))
            dd = math.log(statistics.mean(p["dtwd"]) / statistics.mean(c["dtwd"]))
            d_sea.append(ds)
            d_dtwd.append(dd)
            pos += ds > 0
            sep += c["mean_div_displacement"] < -0.5 and p["mean_div_displacement"] > -0.5
            for v, r in (("code", c), ("paper", p)):
                w5[v] += all(x <= 5 for x in r["final_dist_to_goal"])
                absdiv[v].append(r["mean_abs_div_displacement"])
            rec["per_shape"][s] = {"d_sea": ds, "d_dtwd": dd}
        m, sd, ci = tci(d_sea)
        dm, dsd, dci = tci(d_dtwd)
        rec.update({"primary_endpoint": m, "sd_d": sd, "ci95": ci, "positive": pos, "separated": sep,
                    "dtwd_log_ratio_mean": dm, "dtwd_ci95": dci, "within5": w5,
                    "mean_abs_div": {v: statistics.mean(x) for v, x in absdiv.items()}})
        reasons = []
        if sd > 0.26:
            reasons.append("sd")
        if sep < 9:
            reasons.append("mechanism")
        lo_ok = ci[0] > 0.15
        verdict = "inconclusive" if reasons or not lo_ok else "H1"
        rec["verdict"] = verdict

        e = endpoint
        ck("endpoint: n_shapes 12, no failed shapes", e["n_shapes"] == 12 and not e["failed_shapes"])
        ck("endpoint: mean d recomputed", close(m, e["mean_d"]), f"{m:.6f} vs {e['mean_d']:.6f}")
        ck("endpoint: SD of d recomputed", close(sd, e["sd_d"]), f"{sd:.6f} vs {e['sd_d']:.6f}")
        ck("endpoint: 95% t interval (11 df) recomputed", close(ci[0], e["ci95"][0]) and close(ci[1], e["ci95"][1]),
           f"{ci} vs {e['ci95']}")
        ck("endpoint: target_met equals lower bound above 0.15", e["target_met"] == lo_ok)
        ck("endpoint: verdict follows PROTOCOL.md inconclusive rule", e["verdict"] == verdict,
           f"recomputed {verdict}, reasons {reasons}")
        ck("count: sign count", e["sign_count"]["positive"] == pos and e["sign_count"]["negative"] == 12 - pos
           and e["sign_count"]["consistent"] == (max(pos, 12 - pos) >= 10), f"{pos} of 12 positive")
        ck("count: mechanism check separated", e["mechanism_check"]["separated"] == sep
           and e["mechanism_check"]["passed"] == (sep >= 9), f"{sep} of 12")
        sec = e["secondary"]
        ck("secondary: DTWD log ratio mean and interval", close(dm, sec["dtwd_log_ratio"]["mean"])
           and close(dci[0], sec["dtwd_log_ratio"]["ci95"][0]) and close(dci[1], sec["dtwd_log_ratio"]["ci95"][1]))
        ck("count: shapes with all 7 rollouts within 5 units", sec["shapes_all_rollouts_within_5_units"]["code"] == w5["code"]
           and sec["shapes_all_rollouts_within_5_units"]["paper"] == w5["paper"], f"code {w5['code']}, paper {w5['paper']}")
        ck("secondary: mean abs div(F) per variant", all(close(rec["mean_abs_div"][v], sec["mean_abs_div_displacement"][v])
                                                          for v in VARIANTS))
        ps = {x["shape"]: x for x in e["per_shape"]}
        ck("per_shape: same 12 shapes", set(ps) == set(COHORT), f"{sorted(ps)}")
        bad = [s for s in COHORT if s not in ps or not (close(ps[s]["d_sea"], rec["per_shape"][s]["d_sea"])
               and close(ps[s]["d_dtwd"], rec["per_shape"][s]["d_dtwd"])
               and close(ps[s]["sea_code"], recs[f"{s}-code-seed0"]["sea_mean"])
               and close(ps[s]["sea_paper"], recs[f"{s}-paper-seed0"]["sea_mean"]))]
        ck("per_shape: SEA and log ratios match records by shape name", not bad, f"bad {bad}")
    except (KeyError, ValueError, ZeroDivisionError, TypeError) as exc:
        ck("recompute completed", False, repr(exc))
    return checks, rec


def seal_checks():
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        frz = json.load(f)
    bad = [p for p, h in frz["files"].items() if sha(os.path.join(PKG, p)) != h]
    return [{"name": "hashes: all sealed files match results/freeze.json", "ok": not bad,
             "detail": f"{len(frz['files']) - len(bad)} of {len(frz['files'])} match; changed {bad}"}]


def corruptions(recs, rcps, endpoint):
    k = "leaf2-paper-seed0"
    out = []

    def reorder(r, c, e):
        r[k]["dtwd"] = list(reversed(r[k]["dtwd"]))

    def score(r, c, e):
        r[k]["sea"][0] *= 1.01
        r[k]["sea_mean"] = statistics.mean(r[k]["sea"])

    def member(r, c, e):
        dev = json.load(open(os.path.join(PKG, "results", "dev", "bended_line-paper-seed0.json")))
        r.pop(k)
        r["bended_line-paper-seed0"] = dev

    def flip(r, c, e):
        a, b = "angle-code-seed0", "angle-paper-seed0"
        r[a], r[b] = r[b], r[a]
        r[a]["variant"], r[b]["variant"] = "code", "paper"
        c[a], c[b] = c[b], c[a]
        c[a]["cmd"][-2], c[b]["cmd"][-2] = "code", "paper"

    for name, fn in (("reorder per-demo DTWD list in one record", reorder),
                     ("change one SEA score by 1%", score),
                     ("membership: replace a cohort record with the development shape", member),
                     ("label flip: swap code and paper records for one shape", flip)):
        r, c, e = copy.deepcopy(recs), copy.deepcopy(rcps), copy.deepcopy(endpoint)
        fn(r, c, e)
        checks, _ = validate(r, c, e)
        failed = [x["name"] for x in checks if not x["ok"]]
        out.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    return out


def main():
    recs, rcps, endpoint = load()
    checks, rec = validate(recs, rcps, endpoint)
    checks += seal_checks()
    corr = corruptions(recs, rcps, endpoint)
    inputs = {os.path.relpath(os.path.join(EXT, n), PKG): sha(os.path.join(EXT, n)) for n in sorted(os.listdir(EXT))
              if n.endswith(".json")}
    for n in sorted(os.listdir(os.path.join(EXT, "receipts"))):
        p = os.path.join(EXT, "receipts", n)
        inputs[os.path.relpath(p, PKG)] = sha(p)
    for p in ("results/extension-endpoint.json", "results/freeze.json", "PROTOCOL.md"):
        inputs[p] = sha(os.path.join(PKG, p))
    passed = all(x["ok"] for x in checks) and all(x["rejected"] for x in corr)
    out = {"validator": "validate/validate_extension.py", "inputs": inputs, "passed": passed, "checks": checks,
           "corruption_tests": corr, "recomputed": rec,
           "not_recomputed": "per-demo SEA and DTWD values themselves; the rollouts are not stored, so the validator "
                             "takes the 7 per-demo values per run as raw input"}
    path = os.path.join(PKG, "results", "extension-validation.json")
    with open(path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": passed, "checks_ok": sum(x["ok"] for x in checks), "checks": len(checks),
                      "corruptions_rejected": sum(x["rejected"] for x in corr), "corruptions": len(corr),
                      "mean_d": rec.get("primary_endpoint")}))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
