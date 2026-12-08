"""Released-output replay of Table 2: recount revised sentence labels per dataset."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import relabel  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "results", "baseline", "recount.json")


def summarize(rows):
    flips = [r for r in rows if r["orig_faithful"] != r["new_faithful"]]
    return {
        "sentences": len(rows),
        "revised_binary": len(flips),
        "revised_false_negative": sum(r["orig_faithful"] for r in flips),
    }


def main():
    out = {}
    ss, vg, fb = relabel.storysumm(), relabel.verigray(), relabel.farebio()
    out["storysumm"] = summarize(ss)
    out["storysumm"]["at_least_one_no_vote"] = sum(r["no_votes"] >= 1 for r in ss)
    out["storysumm"]["no_vote_histogram"] = {str(k): sum(r["no_votes"] == k for r in ss) for k in range(5)}
    out["verigray"] = summarize(vg)
    out["verigray"]["category_changed"] = sum(r["orig_category"] != r["new_category"] for r in vg)
    out["farebio"] = summarize(fb)
    out["farebio"]["invalid_labels_dropped"] = sum(
        lab not in ("yes", "no") for o in relabel._load("datasets/original_annot/FAREBIO_claim_data.jsonl")
        for lab in o["faithfulness_label"])
    for name in ("storysumm", "verigray", "farebio"):
        out[name]["revised_label_rows"] = len(relabel.revised_label_rows(name))
    from prt.integrity import open_new
    with open_new(OUT) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
