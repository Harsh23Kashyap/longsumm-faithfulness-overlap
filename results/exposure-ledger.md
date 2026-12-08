# Exposure ledger

What has been seen of each data part before the seal.

| Date | Script | Data | What was seen |
|---|---|---|---|
| 2026-12-05 | ad hoc schema reads | all released files | field names, label vocabularies, list lengths, VeriGray category totals in the original file, FaRE-Bio letter codes in revised_label (counts only), one example FaRE-Bio `gpt5-pred` record (row 2, sentence 10, "Hedging Removal") |
| 2026-12-05 | scripts/baseline_recount.py | all three datasets | per-dataset sentence totals, revision totals, false-negative revision totals, StorySumm `subjective` histogram (results/baseline/recount.json) |
| 2026-12-05 | scripts/power_check.py | StorySumm (development slice) | overlap median split and its revision counts, 12 of 246 low against 9 of 247 high |
| 2026-12-05 | scripts/power_check.py | VeriGray, FaRE-Bio | only the false-negative totals (34 and 50) already in the baseline output; no overlap, position or category values |
| 2026-12-05 | ad hoc read | FaRE-Bio revised_label | the set of primary category names (5 names; 1 of 77 records not valid JSON), no counts by category or overlap |

Not seen before the seal: any overlap or position value for VeriGray or FaRE-Bio sentences, any split of their revisions, and the FaRE-Bio primary categories by overlap.
