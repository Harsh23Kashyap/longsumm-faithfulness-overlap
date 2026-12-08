# Protocol: does low word overlap with the source mark wrong "faithful" labels?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-05 before any overlap value of the evaluation cohort was computed (see results/exposure-ledger.md). Sealed files are listed in results/freeze.json.

## Question

In long-form summary faithfulness benchmarks, are sentences first labeled faithful more likely to be revised to unfaithful by the Zhong, Liu and Litman (LAW XX 2026) audit when they share fewer words with the source?

## Hypothesis

Reframing and hedging removal change meaning while reusing few source words, so annotators who check by wording accept them. Among originally faithful sentences, the low overlap half is revised to unfaithful more often than the high overlap half (rate ratio above 1).

## Data

The authors' release at commit 36514bcaeb11dc71da344c55295bfd441247ff61 (inputs and sha256 in FEASIBILITY.md). Labels are read as in BASELINE_FIDELITY.md: VeriGray is unfaithful when the category is fabricated or contradicting; FaRE-Bio sentences labeled "invalided" (7 of 1,465) are dropped, and each FaRE-Bio revised_label row is a flip of the original label. The released counts differ from Table 2 (BASELINE_FIDELITY.md, Verdict); the released per-sentence labels are used as they are.

## Evaluation cohort

- Rule: every sentence of VeriGray and FaRE-Bio whose original label is faithful and whose text has at least one word token. This is the whole of both datasets; it is also the smallest cohort that clears the precision floor, because the power check shows even the full cohort only just resolves a tie (below).
- Development slice, used before the seal: StorySumm (580 sentences, 21 false-negative revisions). It is not part of the evaluation.

## Methods

- Overlap: unigram precision, the share of a sentence's lowercase alphanumeric tokens that occur anywhere in the source document (src/relabel.py).
- Within each dataset, originally faithful sentences are sorted by overlap, ties broken by document then sentence index; the first floor(n/2) form the low half, the rest the high half.
- Event: original label faithful and revised label unfaithful.
- Runner: scripts/run_primary.py <out_dir>, launched through `prt heavy`; it checks the seal, refuses to overwrite primary.json, and logs progress to progress.jsonl.

## Control

Position in the summary, the strongest equally cheap, equally informed predictor: later half of the summary (index at least n_sent/2) against earlier half, on the same rows, same event and same pooled ratio. Overlap is useful only if its ratio is above 1 with an interval excluding 1; the control ratio is reported next to it so a reader can see whether position explains as much.

## Primary endpoint

Mantel-Haenszel rate ratio of revision (low half over high half), stratified by dataset, with a 95% interval from the Greenland-Robins variance. Numerical target: lower 95% bound above 1.0.

## Analysis plan

- Independent unit: the sentence. Sentences within a summary are clustered; the interval ignores this, which is stated as a limit and checked by the per-dataset ratios.
- Expected events: 84 false-negative revisions (34 VeriGray, 50 FaRE-Bio) from results/baseline/recount.json.
- Minimum detectable effect: with 84 events split over two equal arms, the half-width of the 95% interval of log RR at RR = 1 is 0.428, so the design detects RR of about 1.84 at 80% power (results/dev/power_check.json).
- Event floor: at least 10 events in each pooled arm; with fewer the result is inconclusive.
- Equivalence margin for a tie: 0.6 to 1.67. At RR = 1 the projected interval is 0.65 to 1.53, inside the margin. A split into thirds would give 0.59 to 1.69, outside it, which is why halves were chosen before the seal.
- Verdict rule (src/analysis.py `verdict`): lower bound above 1 is supported; upper bound below 1 is reversed; interval inside the margin is a tie; anything else is inconclusive.
- Development slice result, for context only: StorySumm RR 1.34 (95% interval 0.57 to 3.12), 12 of 246 against 9 of 247. An effect of that size is below the minimum detectable effect, so an inconclusive result is a likely outcome and will be reported as such.
- No randomness; no seeds.

## Secondary measures

- Mechanism check: among FaRE-Bio revised sentences, the share whose released primary category (GPT-5 assigned, in revised_label) is Hedging Removal, low half against high half. The released FaRE-Bio taxonomy has five primary categories (External Knowledge Conflation, Fabricated Relational Links, Hedging Removal, Scope & Attachment, Temporal & State Change) and no semantic reframing label, so hedging removal is the only reframing-type category available. Prediction: higher in the low half. Descriptive, no test.
- Per-dataset rate ratios.
- Position control ratio (above).

## Costs

CPU only, seconds. No downloads after the clone, no API calls, no money.

## Rerun tolerance

The analysis is deterministic. A clean rerun from the sealed files must reproduce every count exactly and every ratio to 1e-9.

## Failure handling

A crash or seal failure keeps its log and output directory; a fix goes in AMENDMENT-1.md with a new run directory. If the label reading turns out wrong (for example a field meaning documented later), the result is reported under the sealed reading and the amendment is a separate, labeled analysis.

## Validation scope

The validation covers the counting and the ratio arithmetic on these released files. It does not validate the revised labels themselves, which come from one main adjudicator and LLM votes, nor the Table 2 totals, which the release does not match.

## Unrun

- The sealed primary analysis: `cd <workspace>/toolkit && PYTHONPATH=<workspace>/toolkit python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_primary.py ./results/primary`
- Table 4 of the paper (paid GPT-5 and Gemini-3-Flash checkers): not run, out of scope.
- Novelty search for later work: not run at quick depth.
