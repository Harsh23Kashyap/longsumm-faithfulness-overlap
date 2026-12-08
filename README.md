# Word overlap and revised faithfulness labels in long-form summary audits

This project reanalyses the released annotations from Zhong, Liu and Litman, "Revisiting Faithfulness Annotations for Long-form Summaries" (LAW 2026, ACL Anthology 2026.law-main.12), at repository commit 36514bcaeb11dc71da344c55295bfd441247ff61 (https://github.com/cs329yangzhong/faithfulEval4LongSumm).

## Question

Among summary sentences first labeled faithful, are the ones that share fewer words with the source revised to unfaithful more often in the paper's re-audit?

## Finding

- Lower overlap half: 55 of 1,529 sentences revised (VeriGray 20 of 877, FaRE-Bio 35 of 652).
- Higher overlap half: 29 of 1,529 revised (VeriGray 14 of 877, FaRE-Bio 15 of 652).
- Mantel-Haenszel rate ratio stratified by dataset: 1.90 (95% interval 1.22 to 2.96). The sealed target (lower bound above 1.0) was met.
- Control, position in the summary (later half over earlier half): 42 of 1,376 against 42 of 1,682, rate ratio 1.20 (95% interval 0.79 to 1.84).
- Per dataset: FaRE-Bio 2.33 (1.29 to 4.23); VeriGray 1.43 (0.73 to 2.81), inconclusive on its own.
- Failed: the mechanism check. Hedging Removal was the category of 8 of 35 revised lower overlap FaRE-Bio sentences and 6 of 15 higher overlap ones, the opposite of the prediction.

FINDINGS.md and CLAIMS.md give every number with its limit.

## What was reproduced, extended and built

- Reproduced (released-output replay): Table 2 revision counts were recounted from the released files. They come close but do not match exactly (StorySumm 25 of 580 against 28; FaRE-Bio 77 of 1,458 valid against 78 of 1,445; VeriGray has no reading that gives 69). The order of revision rates across datasets matches. See BASELINE_FIDELITY.md.
- Extended and measured: the overlap analysis above, sealed in PROTOCOL.md before it ran (results/freeze.json), then checked by a separately written validator and a clean rerun.
- Application: a static site in `website/` that compares two revised VeriGray cases side by side, shows the counts by overlap half and exports a case note that a checker ties back to the study data.

## Install and run

Commands run from this folder. `<toolkit dir>` is the directory that contains the `prt` module.

```
git clone https://github.com/cs329yangzhong/faithfulEval4LongSumm private/repo
git -C private/repo checkout 36514bcaeb11dc71da344c55295bfd441247ff61
(cd environment && uv sync --frozen)
PYTHONPATH=<toolkit dir> environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
PYTHONPATH=<toolkit dir> environment/.venv/bin/python -B scripts/run_primary.py "$(mktemp -d)/primary"
python3 validate/validate_primary.py results/primary/primary.json "$(mktemp -d)/validation.json"
```

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run preview` serves on 127.0.0.1 only. Set `SITE_BASE` to the path the host serves under before building (default `./`).

## Evidence labels

- Table 2 recount: released-output replay.
- Primary and control: actual local execution, locally frozen protocol, separately implemented local validation, clean rerun.
- Site: locally QA checked (39 of 39 checks). Hosting: awaiting deployment.
- Cluster-aware interval, Table 4, novelty search: unrun.

## Limits

- The interval treats sentences as independent; sentences from one summary are clustered, so the true interval is likely wider.
- The minimum detectable rate ratio was about 1.84, so 1.90 clears it by a thin margin.
- Overlap is unigram precision against the whole source; no other measure was tried.
- The revised labels were taken as given and not checked.

## Licenses and credits

Our code is MIT (LICENSE). The released annotations are Apache 2.0; VeriGray is CC BY-NC-SA 4.0 per its dataset card. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Prepared by Harsh Kashyap with AI assistance. This project is independent and not affiliated with or endorsed by the paper's authors or the University of Pittsburgh.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
