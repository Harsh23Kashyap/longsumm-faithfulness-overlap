"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os
import re
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
sys.path.insert(0, os.path.join(PKG, "src"))

import analysis  # noqa: E402
import relabel  # noqa: E402

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"\+?\d[\d\s().-]{7,}\d")
# Two or more capitalised words in a row (initials and hyphens allowed) are treated as a possible full name.
NAME = re.compile(r"\b[A-Z][a-z'\u2019A-Z.-]*(?:\s+(?:[A-Z]\.|[A-Z][a-z'\u2019A-Z-]+))+\b")
REDACTED = "[name removed]"


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def redact(text):
    count = 0
    for pattern, repl in ((EMAIL, "[email removed]"), (PHONE, "[phone removed]"), (NAME, REDACTED)):
        text, n = pattern.subn(repl, text)
        count += n
    return text, count


def words(text, vocab):
    out = []
    for piece in re.findall(r"\[[a-z ]+ removed\]|\S+", text):
        if piece.startswith("[") and piece.endswith("removed]"):
            out.append({"w": piece, "shared": None})
            continue
        toks = relabel.tokens(piece)
        out.append({"w": piece, "shared": bool(toks) and all(t in vocab for t in toks)})
    return out


def cases():
    """Revised VeriGray sentences in the evaluation cohort. FaRE-Bio text is left out because its licence was not read."""
    low, high = analysis.strata_for({"verigray": relabel.verigray()})[1]["verigray"]
    out, removed = [], 0
    for half, rows in (("low", low), ("high", high)):
        for r in rows:
            if not analysis.revised(r):
                continue
            text, n = redact(r["sentence"])
            removed += n
            out.append({
                "id": f"vg-{r['doc']}-{r['idx']}", "half": half, "overlap": round(r["overlap"], 2),
                "position": r["idx"] + 1, "n_sent": r["n_sent"],
                "orig_category": r["orig_category"], "new_category": r["new_category"],
                "words": words(text, set(relabel.tokens(r["source"]))), "redactions": n,
            })
    out.sort(key=lambda c: (c["half"] != "low", c["overlap"], c["id"]))
    return out, removed


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    primary = json.load(open(os.path.join(PKG, "results", "primary", "primary.json")))
    case_rows, removed = cases()
    vg = primary["primary"]["strata_low_vs_high"]["verigray"]
    assert sum(c["half"] == "low" for c in case_rows) == vg[0] and sum(c["half"] == "high" for c in case_rows) == vg[2]
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values", "label")} for c in claims],
        "strata": primary["primary"]["strata_low_vs_high"],
        "cases": case_rows, "redactions_total": removed,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(case_rows), "cases,", removed, "redactions")


if __name__ == "__main__":
    main()
