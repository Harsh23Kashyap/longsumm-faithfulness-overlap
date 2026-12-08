# Ideas

## Candidates

1. Lexical overlap as a risk signal. Among sentences first labeled faithful, those with low word overlap with the source (unigram precision) are revised more often, because reframed sentences are where human annotators miss meaning changes. Needs only released text and labels. All three datasets.
2. Position in the summary. Later sentences in a long summary are revised more often, because they compress more source text and carry more inference. Needs only released labels and sentence order.
3. Crowd dissent on StorySumm. Sentences with one or two "No" votes that ended as faithful are revised more often than unanimous ones. The paper already reports 15 of 28 revisions with at least one dissent, so this would add only a rate ratio, and StorySumm alone has 28 revisions.

## Novelty check

Not searched (quick depth). Closest paper already met in the reading: the chosen paper itself (Zhong, Liu and Litman, LAW XX 2026, https://aclanthology.org/2026.law-main.12.pdf), which reports error categories of the revisions (Figure 3) and the StorySumm minority-vote signal, but no overlap or position predictor. Candidate 3 is mostly covered by that paper. Candidates 1 and 2 are not known to be new; that claim is not made.

## Chosen hypothesis

Candidate 1, with position (candidate 2) as the control.

- Mechanism: semantic reframing and hedging removal change meaning while reusing few source words; annotators who check by matching wording accept them. So sentences with low unigram precision against the source, among those first labeled faithful, should carry more false-negative labels.
- Prediction: on the evaluation cohort, the revision rate of the low overlap half (median split within each dataset) is higher than that of the high half (Mantel-Haenszel rate ratio over datasets, above 1 with its 95% interval excluding 1). The first draft compared thirds; the power check in results/dev/power_check.json showed thirds could not resolve a tie, so the design moved to halves before the seal.
- Mechanism check: on FaRE-Bio, where the release gives a primary error category per revision, the share of the Hedging Removal category (the release has no semantic reframing label) is higher among low-overlap revisions than among high-overlap ones. The categories are the release's GPT-5 assigned primary categories, not human labels.
- Outcomes that can be told apart: ratio interval above 1 (supported); interval inside 0.6 to 1.67 (tie, overlap is no help); interval below 1 (reversed); interval spanning 1 and leaving the margin (inconclusive).
