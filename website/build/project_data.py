"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


ENDPOINT = os.path.join(PKG, "results", "extension-endpoint.json")


def shapes():
    """Per-shape values as the exact strings claims C12 and C13 display."""
    rows = json.load(open(ENDPOINT))["per_shape"]
    return [{"shape": r["shape"], "sea_code": f"{r['sea_code']:.1f}", "sea_paper": f"{r['sea_paper']:.1f}",
             "d_sea": f"{r['d_sea']:.3f}", "div_code": f"{r['div_code']:.2f}", "div_paper": f"{r['div_paper']:.2f}",
             "sea_code_raw": r["sea_code"], "sea_paper_raw": r["sea_paper"],
             "all_within_5_code": r["all_within_5_code"], "all_within_5_paper": r["all_within_5_paper"]} for r in rows]


def summary():
    e = json.load(open(ENDPOINT))
    return {"n_shapes": e["n_shapes"], "mean_d": f"{e['mean_d']:+.3f}", "ci_low": f"{e['ci95'][0]:+.3f}", "ci_high": f"{e['ci95'][1]:+.3f}",
            "sd_d": f"{e['sd_d']:.3f}", "verdict": e["verdict"], "positive": e["sign_count"]["positive"],
            "within5_code": e["secondary"]["shapes_all_rollouts_within_5_units"]["code"],
            "within5_paper": e["secondary"]["shapes_all_rollouts_within_5_units"]["paper"]}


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
    data["shapes"] = shapes()
    data["summary"] = summary()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
