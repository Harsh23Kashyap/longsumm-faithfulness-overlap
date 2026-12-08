"""Independent validator for results/primary/primary.json.

Rebuilds every count from the released annotation files using PROTOCOL.md only.
Does not import the producer code in src/ or scripts/.
Usage: validate_primary.py <primary.json> <out.json>
"""
import copy
import hashlib
import json
import math
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.join(PKG, "private", "repo")
TOKEN = re.compile(r"[a-z0-9]+")
CATEGORY = re.compile(r'"primary_category":\s*"([^"]+)"')
UNFAITHFUL_VG = {"fabricated", "contradicting"}
# PROTOCOL.md does not state the normal quantile; 1.96 is the usual rounded value for a 95% interval.
Z95 = 1.96
EXPECTED_SHA = {
    "datasets/original_annot/FAREBIO_claim_data.jsonl": "6e4e2e34593337fa3efc4becfa21ad456bf120293d271c02889faf8a7d854e7e",
    "datasets/original_annot/verigray.jsonl": "a9a4582e1eb96c83bd99c60ba909ee7cea3806b5c67ea735ab2dcc92d68afd39",
    "datasets/revised_annot/revised_verigray.jsonl": "964e100bd5fdd3fb8951e225aa068645cd3d7c2d58fa5238c335c244e76364d7",
    "revised_label/farebio_annotated_result.jsonl": "6d340973c3bb7f56b1e26075af8cfe6897467d667de1c37149124ed20b23143d",
}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def jsonl(rel):
    with open(os.path.join(REPO, rel)) as f:
        return [json.loads(line) for line in f if line.strip()]


def overlap(sentence, source_vocab):
    toks = TOKEN.findall(sentence.lower())
    return sum(t in source_vocab for t in toks) / len(toks) if toks else None


def vg_unfaithful(label, split=True):
    """One released label is compound ("fabricated|explicitly-supported", document 394, sentence 1).
    PROTOCOL.md calls a VeriGray sentence unfaithful when its category is fabricated or contradicting;
    the validator reads a compound label as unfaithful when any part is. The whole-string reading is
    reported as a sensitivity check."""
    parts = label.strip().lower().split("|") if split else [label.strip().lower()]
    return any(p in UNFAITHFUL_VG for p in parts)


def verigray_rows(split=True):
    orig = jsonl("datasets/original_annot/verigray.jsonl")
    rev = jsonl("datasets/revised_annot/revised_verigray.jsonl")
    assert len(orig) == len(rev)
    rows = []
    for d, (o, r) in enumerate(zip(orig, rev)):
        assert len(o["sentences"]) == len(r["sentences"])
        vocab = set(TOKEN.findall(o["question"].lower()))
        n = len(o["sentences"])
        for i, (so, sr) in enumerate(zip(o["sentences"], r["sentences"])):
            rows.append({"doc": d, "idx": i, "n_sent": n, "ov": overlap(so["text"], vocab),
                         "orig_faithful": not vg_unfaithful(so["annotation"], split),
                         "rev_unfaithful": vg_unfaithful(sr["annotation"], split)})
    return rows


def farebio_rows():
    orig = jsonl("datasets/original_annot/FAREBIO_claim_data.jsonl")
    with open(os.path.join(REPO, "revised_label/farebio_annotated_result.jsonl")) as f:
        flips = json.load(f)
    flip_keys = {(int(x["row_id"]), int(x["sentence_id"])) for x in flips}
    cats = {}
    for x in flips:
        m = CATEGORY.search(x.get("gpt5-pred") or "")
        cats[(int(x["row_id"]), int(x["sentence_id"]))] = m.group(1).lower() if m else None
    rows = []
    for d, o in enumerate(orig):
        vocab = set(TOKEN.findall(o["doc"].lower()))
        n = len(o["generated_summary"])
        for i, (s, lab) in enumerate(zip(o["generated_summary"], o["faithfulness_label"])):
            lab = lab.strip().lower()
            if lab == "invalided":
                continue
            faithful = lab == "yes"
            flipped = (d, i) in flip_keys
            rows.append({"doc": d, "idx": i, "n_sent": n, "ov": overlap(s, vocab),
                         "orig_faithful": faithful, "rev_unfaithful": (not faithful) != flipped,
                         "cat": cats.get((d, i))})
    return rows, len(flip_keys)


def cohort(rows):
    return [r for r in rows if r["orig_faithful"] and r["ov"] is not None]


def halves(rows):
    s = sorted(rows, key=lambda r: (r["ov"], r["doc"], r["idx"]))
    k = len(s) // 2
    return s[:k], s[k:]


def cell(a_rows, b_rows):
    ev = lambda rs: sum(r["rev_unfaithful"] for r in rs)
    return [ev(a_rows), len(a_rows), ev(b_rows), len(b_rows)]


def mh_rr(strata):
    """Mantel-Haenszel rate ratio with Greenland-Robins variance of log RR."""
    num = den = var_num = 0.0
    for a, n1, c, n0 in strata:
        N = n1 + n0
        num += a * n0 / N
        den += c * n1 / N
        var_num += (n1 * n0 * (a + c) - a * c * N) / N ** 2
    rr = num / den
    se = math.sqrt(var_num / (num * den))
    return rr, math.exp(math.log(rr) - Z95 * se), math.exp(math.log(rr) + Z95 * se)


def verdict(rr, lo, hi):
    if lo > 1:
        return "supported"
    if hi < 1:
        return "reversed"
    if lo >= 0.6 and hi <= 1.67:
        return "tie"
    return "inconclusive"


def recompute(data):
    out = {"primary": {"strata_low_vs_high": {}}, "control_position": {"strata_late_vs_early": {}},
           "mechanism_check_farebio": {}, "per_dataset_rr": {}}
    halves_by = {}
    for name, rows in data.items():
        c = cohort(rows)
        lo, hi = halves(c)
        halves_by[name] = (lo, hi)
        out["primary"]["strata_low_vs_high"][name] = cell(lo, hi)
        late = [r for r in c if r["idx"] >= r["n_sent"] / 2]
        early = [r for r in c if r["idx"] < r["n_sent"] / 2]
        out["control_position"]["strata_late_vs_early"][name] = cell(late, early)
    st = list(out["primary"]["strata_low_vs_high"].values())
    rr, lo, hi = mh_rr(st)
    out["primary"].update({"rr": rr, "lo95": lo, "hi95": hi, "verdict": verdict(rr, lo, hi)})
    prr, plo, phi = mh_rr(list(out["control_position"]["strata_late_vs_early"].values()))
    out["control_position"].update({"rr": prr, "lo95": plo, "hi95": phi})
    for arm, rs in zip(("low", "high"), halves_by["farebio"]):
        ev = [r for r in rs if r["rev_unfaithful"]]
        out["mechanism_check_farebio"][arm] = {
            "events": len(ev), "categorized": sum(r.get("cat") is not None for r in ev),
            "reframing_or_hedging": sum(r.get("cat") == "hedging removal" for r in ev)}
    for name, s in out["primary"]["strata_low_vs_high"].items():
        out["per_dataset_rr"][name] = list(mh_rr([s]))
    return out, halves_by


def compare(ref, got, path="", tol=1e-9):
    diffs = []
    if isinstance(ref, dict):
        if not isinstance(got, dict) or list(ref.keys()) != list(got.keys()):
            return [f"{path}: keys or key order differ"]
        for k in ref:
            diffs += compare(ref[k], got[k], f"{path}.{k}", tol)
    elif isinstance(ref, (list, tuple)):
        if not isinstance(got, (list, tuple)) or len(ref) != len(got):
            return [f"{path}: length differs"]
        for i, (x, y) in enumerate(zip(ref, got)):
            diffs += compare(x, y, f"{path}[{i}]", tol)
    elif isinstance(ref, bool) or isinstance(ref, str) or isinstance(ref, int) and isinstance(got, int):
        if ref != got:
            diffs.append(f"{path}: {ref!r} != {got!r}")
    else:
        if not isinstance(got, (int, float)) or abs(ref - got) > tol:
            diffs.append(f"{path}: {ref!r} != {got!r}")
    return diffs


def main(primary_path, out_path):
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    checks = []
    add = lambda name, ok, detail="": checks.append({"name": name, "ok": bool(ok), "detail": detail})
    for rel, want in EXPECTED_SHA.items():
        got = sha(os.path.join(REPO, rel))
        add(f"sha256 {rel}", got == want, got)
    with open(primary_path) as f:
        reported = json.load(f)
    vg = verigray_rows()
    fb, n_flips = farebio_rows()
    data = {"verigray": vg, "farebio": fb}

    add("VeriGray sentence total 2,044", len(vg) == 2044, str(len(vg)))
    add("FaRE-Bio valid sentences 1,458", len(fb) == 1458, str(len(fb)))
    add("FaRE-Bio revised_label rows 77", n_flips == 77, str(n_flips))
    vg_c, fb_c = cohort(vg), cohort(fb)
    add("VeriGray cohort 1,754", len(vg_c) == 1754, str(len(vg_c)))
    add("FaRE-Bio cohort 1,304", len(fb_c) == 1304, str(len(fb_c)))
    ev = sum(r["rev_unfaithful"] for r in vg_c + fb_c)
    add("total events 84 (34 VeriGray, 50 FaRE-Bio)",
        ev == 84 and sum(r["rev_unfaithful"] for r in vg_c) == 34, str(ev))

    rec, hv = recompute(data)
    for name, (lo, hi) in hv.items():
        ids_lo = {(r["doc"], r["idx"]) for r in lo}
        ids_hi = {(r["doc"], r["idx"]) for r in hi}
        add(f"{name} halves disjoint and cover the cohort",
            not (ids_lo & ids_hi) and len(ids_lo | ids_hi) == len(cohort(data[name])) and len(lo) == len(cohort(data[name])) // 2)
        add(f"{name} low half max overlap <= high half min overlap", max(r["ov"] for r in lo) <= min(r["ov"] for r in hi))
        late_early = rec["control_position"]["strata_late_vs_early"][name]
        add(f"{name} control arms partition the cohort", late_early[1] + late_early[3] == len(cohort(data[name])))
    m = rec["mechanism_check_farebio"]
    add("mechanism events equal FaRE-Bio primary events",
        m["low"]["events"] == rec["primary"]["strata_low_vs_high"]["farebio"][0]
        and m["high"]["events"] == rec["primary"]["strata_low_vs_high"]["farebio"][2])
    alt, _ = recompute({"verigray": verigray_rows(split=False), "farebio": fb})
    ap = alt["primary"]
    add("sensitivity: compound VeriGray label read as one string (not the sealed reading)",
        ap["verdict"] == rec["primary"]["verdict"],
        f"VeriGray strata {ap['strata_low_vs_high']['verigray']}, RR {ap['rr']:.4f} "
        f"(95% interval {ap['lo95']:.4f} to {ap['hi95']:.4f}), verdict {ap['verdict']}")
    diffs = compare(rec, reported)
    add("recomputed output equals primary.json (counts exact, ratios 1e-9)", not diffs, "; ".join(diffs[:5]))

    # Planted corruptions: each must make the comparison fail.
    corruptions = []

    def planted(name, fn):
        bad = copy.deepcopy(reported)
        fn(bad)
        corruptions.append({"name": name, "rejected": bool(compare(rec, bad))})

    def reorder(b):
        s = b["primary"]["strata_low_vs_high"]
        b["primary"]["strata_low_vs_high"] = {"farebio": s["farebio"], "verigray": s["verigray"]}

    def swap_arms(b):
        x = b["primary"]["strata_low_vs_high"]["verigray"]
        b["primary"]["strata_low_vs_high"]["verigray"] = [x[2], x[3], x[0], x[1]]

    planted("reorder strata (dataset order swapped)", reorder)
    planted("reorder arms (low and high swapped in VeriGray)", swap_arms)
    planted("score change (rr + 1e-6)", lambda b: b["primary"].__setitem__("rr", b["primary"]["rr"] + 1e-6))
    planted("score change (control lo95 x 1.01)",
            lambda b: b["control_position"].__setitem__("lo95", b["control_position"]["lo95"] * 1.01))
    planted("verdict change", lambda b: b["primary"].__setitem__("verdict", "inconclusive"))

    # Row-level corruptions applied to the rebuilt rows, compared against primary.json.
    def row_corruption(name, mutate):
        d2 = copy.deepcopy(data)
        mutate(d2)
        got, _ = recompute(d2)
        corruptions.append({"name": name, "rejected": bool(compare(got, reported))})

    def flip_label(d2):
        r = next(r for r in d2["farebio"] if r["orig_faithful"] and not r["rev_unfaithful"])
        r["rev_unfaithful"] = True

    def membership(d2):
        # move the lowest overlap VeriGray cohort sentence into the high half by raising its score
        r = min(cohort(d2["verigray"]), key=lambda r: (r["ov"], r["doc"], r["idx"]))
        if not r["rev_unfaithful"]:
            r = min((x for x in cohort(d2["verigray"]) if x["rev_unfaithful"]),
                    key=lambda r: (r["ov"], r["doc"], r["idx"]))
        r["ov"] = 1.5

    def drop_row(d2):
        d2["farebio"].remove(next(r for r in d2["farebio"] if r["orig_faithful"] and r["rev_unfaithful"]))

    row_corruption("label flip (one FaRE-Bio unrevised sentence marked revised)", flip_label)
    row_corruption("membership change (one VeriGray event moved from low to high half)", membership)
    row_corruption("membership change (one FaRE-Bio event dropped from the cohort)", drop_row)

    passed = all(c["ok"] for c in checks) and all(c["rejected"] for c in corruptions)
    record = {
        "validator": "validate/validate_primary.py",
        "inputs": {os.path.relpath(primary_path, PKG): sha(primary_path),
                   **{"private/repo/" + k: v for k, v in EXPECTED_SHA.items()}},
        "passed": passed,
        "checks": checks,
        "corruption_tests": corruptions,
        "recomputed": {"primary_endpoint": rec["primary"]["rr"], "lo95": rec["primary"]["lo95"],
                       "hi95": rec["primary"]["hi95"], "verdict": rec["primary"]["verdict"],
                       "control_rr": rec["control_position"]["rr"], "events": ev},
    }
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [c for c in checks if not c["ok"]],
                      "corruptions": corruptions}, indent=1))
    return 0 if passed else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
