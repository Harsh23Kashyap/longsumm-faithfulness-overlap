# Gap

## Demonstrated

Zhong, Liu and Litman (LAW XX, 2026) audit sentence-level faithfulness labels in three benchmarks of long-form LLM summaries: StorySumm (580 sentences, crowd labels with adjudication), VeriGray (2,044 sentences, double annotation plus LLM review) and FaRE-Bio (1,445 sentences, single annotation by medical doctors). A GPT-5 based tool (DESCRIBE) flags sentences where it disagrees with the gold label; the first author adjudicates each flag, and three LLMs vote on each proposed revision. Table 2 reports 28 of 580, 69 of 2,044 and 78 of 1,445 labels revised as objectively incorrect. Figure 3 groups revisions by error type; semantic reframing plus hedging removal is about 70% of revisions in VeriGray and FaRE-Bio. Re-scoring four LLM checkers on the revised labels changes 12 of 24 rank slots (Table 4). Assumptions: one main adjudicator, English only, and the audit only sees sentences that DESCRIBE flagged.

## Reproducible here

- Table 2 revision counts and the StorySumm false-negative count (21 of 28), recounted from the released original and revised label files. No model calls.
- The StorySumm vote statistic (151 of 580 sentences with at least one "No"), if the released `subjective` field holds the vote count.
- Sentence-level features that need only the source text and the summary sentence, such as word overlap with the source and position in the summary.
- Not reproducible here: Table 4 (paid GPT-5 and Gemini-3-Flash calls, predictions not released) and the DESCRIBE flagging step (GPT-5 backbone).

## Weakness

The paper reports where revisions fall by error category, but not which sentences in a benchmark are at risk of a wrong label before any audit runs. Its audit set is chosen by DESCRIBE disagreement, which the authors name as a circularity risk. A cheap, model-free signal that predicts which sentences carry wrong labels would let a benchmark owner target re-annotation without a GPT-5 pass, and would give an outside check on whether the revisions follow a pattern the audit tool did not create. The paper's own category result (reframing and hedging dominate) suggests such a signal: sentences that restate the source in new words are where annotators should miss errors most.

## Prior work

The paper itself reports minority-vote signals on StorySumm (15 of 28 revisions had at least one dissenting crowd worker) but no lexical or positional predictor. The StorySumm and VeriGray source papers were not read. No search for later work was run at quick depth; see IDEAS.md.

## Outcomes

- Useful: among sentences first labeled faithful, the low half by word overlap with the source is revised at a clearly higher rate than the high half, on data not used to design the test, and revisions in the low-overlap half are more often of the reframing type.
- Tie: the rate ratio's confidence interval sits inside the equivalence margin set in PROTOCOL.md; overlap does not help target re-annotation.
- Failure: the high-overlap half is revised more often, or the cohort has too few revisions to resolve either result (inconclusive, reported as such).
