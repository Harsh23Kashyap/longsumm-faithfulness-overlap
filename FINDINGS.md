# Findings: low word overlap and wrong "faithful" labels in long-form summary benchmarks

Paper: Zhong, Liu and Litman, "Revisiting Faithfulness Annotations for Long-form Summaries" (LAW 2026). Data: the authors' release at commit 36514bcaeb11dc71da344c55295bfd441247ff61.

## Primary result

Among sentences first labeled faithful, the half with lower word overlap with the source was revised to unfaithful more often than the higher overlap half.

- Low overlap half: 55 of 1,529 sentences revised (3.6%). VeriGray 20 of 877, FaRE-Bio 35 of 652.
- High overlap half: 29 of 1,529 sentences revised (1.9%). VeriGray 14 of 877, FaRE-Bio 15 of 652.
- Mantel-Haenszel rate ratio, stratified by dataset: 1.90 (95% interval 1.22 to 2.96). The sealed target was a lower bound above 1.0, so the verdict under the protocol is "supported".
- Events: 84 of 3,058 faithful sentences. The event floor of 10 per arm was met (55 and 29).
- Evidence label: actual local execution, then separately implemented local validation and clean rerun.

## Control beside it

Position in the summary (later half over earlier half, same sentences, same event): 42 of 1,376 against 42 of 1,682, rate ratio 1.20 (95% interval 0.79 to 1.84). The interval includes 1, so position does not separate revised sentences the way overlap does.

## Per dataset

- FaRE-Bio: rate ratio 2.33 (95% interval 1.29 to 4.23).
- VeriGray: rate ratio 1.43 (95% interval 0.73 to 2.81), interval includes 1.

The pooled result leans on FaRE-Bio. On VeriGray alone the result is inconclusive.

## What failed

- Mechanism check: the hypothesis says hedging removal reuses source words, so it should be more common among revised low overlap sentences. In FaRE-Bio, Hedging Removal was the category of 8 of 35 revised low overlap sentences (23%) and 6 of 15 revised high overlap sentences (40%). The prediction was not met. Overlap predicts revision here, but this check does not support the proposed reason.
- Baseline recount: the released files do not reproduce Table 2 exactly. StorySumm has 25 revised sentences of 580 (paper: 28), FaRE-Bio 77 of 1,458 valid sentences (paper: 78 of 1,445), and VeriGray matches no reading we tried (58 binary flips, 98 category changes; paper: 69). We read this as a difference between the released files and the files behind the table, not as an error in the paper; the cause was not found. The order of revision rates across datasets is the same as in the paper (FaRE-Bio 5.3%, StorySumm 4.3%, VeriGray 2.8%, against 5.4%, 4.8%, 3.4%).
- A planned idea that used crowd "No" votes was dropped: the `subjective` field gives 103 StorySumm sentences with at least one such vote, not the paper's 151, so we do not read it as a vote count.

## Validation and rerun

- An independent validator rebuilt every count from the released files using the protocol text only and imported no analysis code. Every count matched exactly and every ratio to 1e-9. It rejected 8 of 8 planted corruptions.
- One reading the protocol left open: VeriGray document 394, sentence 1, has the compound label "fabricated|explicitly-supported". The sealed run treats it as unfaithful. Read the other way, it joins the cohort as an event and the pooled ratio becomes 1.83 (95% interval 1.18 to 2.85), still supported.
- A clean rerun into a new directory matched 19 of 19 output fields. Tests pass 9 of 9.

## Limits

- The interval treats each sentence as independent. Sentences from one summary are clustered, so the true interval is likely wider.
- The revised labels come from one main adjudicator plus LLM votes. We did not check them.
- The minimum detectable rate ratio was about 1.84. The observed 1.90 is just above it, so the margin is thin.
- Overlap is plain unigram precision against the whole source document. Other overlap measures were not tried.
- StorySumm was used only as a development slice (rate ratio 1.34, 95% interval 0.57 to 3.12) and is not part of the evaluation.

## Unrun

- Baseline recount rerun into a new directory: scripts/baseline_recount.py writes to a fixed path and refuses to overwrite. Command once it takes an output path: `cd <workspace>/toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 ./environment/.venv/bin/python -B ./scripts/baseline_recount.py`
- Table 4 of the paper (paid GPT-5 and Gemini-3-Flash checkers): not run, out of scope.
- A cluster-aware interval (for example a bootstrap over summaries): not run.
- Novelty search for prior work on overlap and label revision: not run at quick depth.
