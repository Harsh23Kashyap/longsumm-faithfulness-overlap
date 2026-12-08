# Baseline fidelity

Evidence label for the baseline: released-output replay. Nothing is retrained or re-inferred; the authors released the original and revised labels, so the baseline checks that a recount of those files gives the paper's numbers.

## Reported

- Table 2 (page 5 of the LAW XX paper): labels revised as objectively incorrect.
  - StorySumm: 28 of 580 sentences (4.8%)
  - VeriGray: 69 of 2,044 sentences (3.4%)
  - FaRE-Bio: 78 of 1,445 sentences (5.4%)
- Section 4 text on StorySumm: 21 of the 28 revisions were false negatives (originally labeled faithful).
- Section 4 text on StorySumm votes: 151 of 580 sentences got at least one "No" vote.

## Ours

- Input: the repository at commit 36514bcaeb11dc71da344c55295bfd441247ff61, files under datasets/ and revised_label/.
- StorySumm and VeriGray: a sentence counts as revised when its label in datasets/revised_annot differs from datasets/original_annot (StorySumm `errors` list; VeriGray `sentences[].annotation`, mapped to faithful or unfaithful).
- FaRE-Bio has no revised_annot file in the release. Its revised count comes from revised_label/farebio_annotated_result.jsonl, counting rows whose new prediction differs from the original one.
- Second count for every dataset: rows in revised_label/*.jsonl where the new and original predictions differ.
- StorySumm vote count: the `subjective` list is read as the number of "No" votes per sentence. This reading is our assumption; the README does not define the field.
- Sentence totals: summed list lengths in the original files.

## Tolerance

Written before the recount ran.

- Sentence totals: exact match (580, 2,044, 1,445).
- Revised counts: exact match is "reproduced". A difference of 1 to 3 sentences per dataset is "within tolerance, explained" only if a specific cause is found (for example a revision that only changes case or rationale). A larger gap is a discrepancy, recorded with both counts, and the design must then use the released per-sentence labels as they are rather than the paper's totals.
- StorySumm false negatives: exact match 21 of 28.
- StorySumm sentences with at least one "No" vote: exact match 151, otherwise the vote reading is rejected and the dissent idea is dropped.

## Verdict

Run 2026-12-05 with scripts/baseline_recount.py through `prt heavy`; output results/baseline/recount.json, receipt results/baseline/receipt-recount.json.gz, log results/baseline/recount.log (0.154 s, exit 0). Evidence label: released-output replay.

| Quantity | Paper | Ours | Against tolerance |
|---|---|---|---|
| StorySumm sentences | 580 | 580 | exact |
| VeriGray sentences | 2,044 | 2,044 | exact |
| FaRE-Bio sentences | 1,445 | 1,458 valid (1,465 minus 7 labeled "invalided") | discrepancy, 13 more |
| StorySumm revised | 28 | 25 (binary flips; 25 revised_label rows) | discrepancy, 3 fewer, cause not found |
| StorySumm false negatives | 21 of 28 | 21 of 25 | count exact, denominator differs |
| VeriGray revised | 69 | 58 binary flips; 98 category changes; 88 revised_label rows | discrepancy under every reading |
| FaRE-Bio revised | 78 | 77 revised_label rows | discrepancy, 1 fewer, cause not found |
| StorySumm sentences with at least one "No" vote | 151 | 103 under our reading of `subjective` | reading rejected |

Verdict: not reproduced exactly. Sentence totals match for two of three datasets. The released files hold fewer StorySumm and FaRE-Bio revisions than Table 2 (25 of 28, 77 of 78), and VeriGray matches no reading tried. The revision ordering by rate is kept: FaRE-Bio 77 of 1,458 (5.3%), StorySumm 25 of 580 (4.3%), VeriGray 58 of 2,044 (2.8%), against the paper's 5.4%, 4.8%, 3.4%. Decision under the tolerance rule: the design uses the released per-sentence labels as they are, with VeriGray read as binary (fabricated or contradicting is unfaithful), and does not rely on the Table 2 totals. The `subjective` field is not a "No" vote count as we read it, so the crowd-dissent idea is dropped.
