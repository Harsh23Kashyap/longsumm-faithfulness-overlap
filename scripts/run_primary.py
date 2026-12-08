"""Sealed primary analysis on the evaluation cohort (VeriGray and FaRE-Bio). Usage: run_primary.py <out_dir>"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import analysis  # noqa: E402
import relabel  # noqa: E402
from prt.integrity import append_progress, check_seal, open_new  # noqa: E402

# One released record is not valid JSON, so the category is read with a pattern.
CATEGORY = re.compile(r'"primary_category":\s*"([^"]+)"')


def position_strata(datasets):
    """Control predictor: later half of the summary versus earlier half, same rows as the overlap split."""
    strata = {}
    for name, rows in datasets.items():
        fr = [r for r in rows if r["orig_faithful"]]
        late = [r for r in fr if r["idx"] >= r["n_sent"] / 2]
        early = [r for r in fr if r["idx"] < r["n_sent"] / 2]
        strata[name] = (sum(map(analysis.revised, late)), len(late), sum(map(analysis.revised, early)), len(early))
    return strata


def mechanism_check(halves):
    cats = {}
    for x in relabel.revised_label_rows("farebio"):
        m = CATEGORY.search(x.get("gpt5-pred") or "")
        cats[(x["row_id"], x["sentence_id"])] = m.group(1).lower() if m else None
    out = {}
    for arm, rows in zip(("low", "high"), halves["farebio"]):
        events = [r for r in rows if analysis.revised(r)]
        labelled = [cats.get(r["key"]) for r in events]
        out[arm] = {"events": len(events), "categorized": sum(c is not None for c in labelled),
                    "reframing_or_hedging": sum(c in analysis.REFRAMING for c in labelled)}
    return out


def main(out_dir):
    problems = check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    target = os.path.join(out_dir, "primary.json")
    if os.path.exists(target):
        sys.exit(f"refusing to overwrite {target}")
    os.makedirs(out_dir, exist_ok=True)
    progress = os.path.join(out_dir, "progress.jsonl")
    append_progress(progress, {"step": "start"})
    datasets = {"verigray": relabel.verigray(), "farebio": relabel.farebio()}
    strata, halves = analysis.strata_for(datasets)
    rr, lo, hi = analysis.mantel_haenszel_rr(list(strata.values()))
    prr, plo, phi = analysis.mantel_haenszel_rr(list(position_strata(datasets).values()))
    result = {
        "primary": {"strata_low_vs_high": strata, "rr": rr, "lo95": lo, "hi95": hi,
                    "verdict": analysis.verdict(rr, lo, hi)},
        "control_position": {"strata_late_vs_early": position_strata(datasets), "rr": prr, "lo95": plo, "hi95": phi},
        "mechanism_check_farebio": mechanism_check(halves),
        "per_dataset_rr": {n: analysis.mantel_haenszel_rr([s]) for n, s in strata.items()},
    }
    with open_new(target) as f:
        json.dump(result, f, indent=1)
    append_progress(progress, {"step": "done"})
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
