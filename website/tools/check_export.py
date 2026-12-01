"""Accept an export only if its provenance and every exported value match the built data.json."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "dist", "data.json")
FIELDS = ("shape", "sea_code", "sea_paper", "d_sea", "div_code", "div_paper", "all_within_5_code", "all_within_5_paper")


def main(path):
    exp = json.load(open(path))
    data = json.load(open(DATA))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    if exp.get("schema") != 1 or exp.get("package_version") != data["package_version"]:
        problems.append("schema or package version differs")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from data.json")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        problems.append("claim ids missing or unknown")
    rows = {r["shape"]: r for r in data["shapes"]}
    for key in ("selected", "compared"):
        row = exp.get(key) or {}
        ref = rows.get(row.get("shape"))
        if not ref:
            problems.append(f"{key}: unknown shape")
            continue
        for f in FIELDS:
            if row.get(f) != ref[f]:
                problems.append(f"{key} {row['shape']} {f} differs")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
