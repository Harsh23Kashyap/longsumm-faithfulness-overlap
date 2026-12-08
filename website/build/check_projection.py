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
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"] or src["label"] != c["label"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    primary = json.load(open(os.path.join(PKG, "results", "primary", "primary.json")))
    if data["strata"] != primary["primary"]["strata_low_vs_high"]:
        problems.append("strata differ from results/primary/primary.json")
    sys.path.insert(0, os.path.dirname(__file__))
    import project_data
    expected, removed = project_data.cases()
    if data["cases"] != expected or data["redactions_total"] != removed:
        problems.append("cases differ from a fresh projection of the released files")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    import hashlib
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
