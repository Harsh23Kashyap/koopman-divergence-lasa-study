"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    sys.path.insert(0, os.path.dirname(__file__))
    import project_data
    if data.get("shapes") != json.loads(json.dumps(project_data.shapes())):
        problems.append("shapes differ from results/extension-endpoint.json")
    if data.get("summary") != project_data.summary():
        problems.append("summary differs from results/extension-endpoint.json")
    shown = {v for c in claims.values() for v in c["display_values"]}
    for row in data.get("shapes", []):
        for key in ("sea_code", "sea_paper", "d_sea", "div_code", "div_paper"):
            if row[key] not in shown:
                problems.append(f"{row['shape']} {key} {row[key]} is in no claim's display_values")
    for key in ("mean_d", "ci_low", "ci_high", "sd_d"):
        if data["summary"][key] not in shown:
            problems.append(f"summary {key} {data['summary'][key]} is in no claim's display_values")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
