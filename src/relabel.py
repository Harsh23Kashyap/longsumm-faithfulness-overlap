"""Load the released original and revised faithfulness labels as one sentence table."""
import json
import os
import re

REPO = os.environ.get("RELABEL_REPO", os.path.join(os.path.dirname(__file__), "..", "private", "repo"))

# VeriGray categories that the VeriGray authors treat as unfaithful.
VG_UNFAITHFUL = {"fabricated", "contradicting"}
TOKEN = re.compile(r"[a-z0-9]+")


def _load(rel):
    path = os.path.join(REPO, rel)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return [json.loads(line) for line in text.splitlines() if line.strip()]


def tokens(text):
    return TOKEN.findall(text.lower())


def unigram_precision(sentence, source):
    """Share of the sentence's word tokens that also occur in the source."""
    sent = tokens(sentence)
    if not sent:
        return None
    vocab = set(tokens(source))
    return sum(t in vocab for t in sent) / len(sent)


def storysumm():
    orig = _load("datasets/original_annot/storysumm_w_subj.json")
    rev = _load("datasets/revised_annot/revised_storysumm_w_subj.json")
    rows = []
    for key, o in orig.items():
        r = rev[key]
        for i, sent in enumerate(o["summary"]):
            rows.append({
                "dataset": "storysumm", "doc": key, "idx": i, "n_sent": len(o["summary"]),
                "sentence": sent, "source": o["story"],
                "orig_faithful": o["errors"][i] == 1, "new_faithful": r["errors"][i] == 1,
                "no_votes": o["subjective"][i],
            })
    return rows


def _vg_faithful(label):
    return not (set(label.lower().split("|")) & VG_UNFAITHFUL)


def verigray():
    orig = _load("datasets/original_annot/verigray.jsonl")
    rev = _load("datasets/revised_annot/revised_verigray.jsonl")
    rows = []
    for d, (o, r) in enumerate(zip(orig, rev)):
        for i, (so, sr) in enumerate(zip(o["sentences"], r["sentences"])):
            rows.append({
                "dataset": "verigray", "doc": d, "idx": i, "n_sent": len(o["sentences"]),
                "sentence": so["text"], "source": o["question"],
                "orig_faithful": _vg_faithful(so["annotation"]), "new_faithful": _vg_faithful(sr["annotation"]),
                "orig_category": so["annotation"].lower(), "new_category": sr["annotation"].lower(),
            })
    return rows


def farebio():
    """FaRE-Bio has no revised file; revisions come from revised_label rows keyed by (row_id, sentence_id)."""
    orig = _load("datasets/original_annot/FAREBIO_claim_data.jsonl")
    # The letter scale in annotation_new is not documented, so every listed row is read as a flip of the original label.
    revised = {(x["row_id"], x["sentence_id"]) for x in _load("revised_label/farebio_annotated_result.jsonl")}
    rows = []
    for d, o in enumerate(orig):
        for i, (sent, lab) in enumerate(zip(o["generated_summary"], o["faithfulness_label"])):
            if lab not in ("yes", "no"):
                continue
            faithful = lab == "yes"
            key = (o.get("id", d), i)
            new_faithful = (not faithful) if key in revised else faithful
            rows.append({
                "dataset": "farebio", "doc": d, "idx": i, "n_sent": len(o["generated_summary"]),
                "sentence": sent, "source": o["doc"],
                "orig_faithful": faithful, "new_faithful": new_faithful,
                "in_revised_label": key in revised, "key": key,
            })
    return rows


def revised_label_rows(name):
    return _load(f"revised_label/{name}_annotated_result.jsonl")


def all_rows():
    return storysumm() + verigray() + farebio()
