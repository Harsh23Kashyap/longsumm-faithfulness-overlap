"""Check an exported case note against the projected study data. Exit 0 if every field ties back, 1 otherwise."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(path):
    note = json.load(open(path))
    data = json.load(open(next(p for p in CANDIDATES if os.path.exists(p))))
    problems = []
    if note.get("schema") != 1 or note.get("kind") != "case-note":
        problems.append("not a case note")
    if note.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the study data")
    if note.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    claim_ids = {c["id"] for c in data["claims"]}
    if not note.get("claim_ids") or not set(note["claim_ids"]) <= claim_ids:
        problems.append("claim ids missing or unknown")
    cases = {c["id"]: c for c in data["cases"]}
    if len(note.get("cases", [])) != 2:
        problems.append("a case note holds exactly two cases")
    for c in note.get("cases", []):
        src = cases.get(c.get("id"))
        if not src:
            problems.append(f"case {c.get('id')} not in the data")
            continue
        for k in ("half", "overlap", "orig_category", "new_category", "position"):
            if c.get(k) != src[k]:
                problems.append(f"case {c['id']} field {k} differs")
    for p in problems:
        print("FAIL", p)
    print("case note check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
