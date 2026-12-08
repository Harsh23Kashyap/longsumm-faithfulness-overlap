# Paper selection

Speed-first rule (1 Dec): at most 2 candidates, take the first that passes the gate. No paper was named or offered by the professor. Checked 2026-12-05.

## Candidate 1: ArgRewrite V.2: an annotated argumentative revisions corpus

- Venue and year: Language Resources and Evaluation, 2022 (DOI 10.1007/s10579-021-09567-z)
- Authors: Omid Kashefi, Tazin Afrin, Meghan Dale, Christopher Olshefski, Amanda Godley, Diane Litman, Rebecca Hwa (University of Pittsburgh). Litman is sixth of seven authors.
- Open access: https://arxiv.org/abs/2206.01677 (33 pages)
- Code: none released with the paper.
- Data: Section 4 says the corpus "is available from http://argrewrite.cs.pitt.edu". On 2026-12-05 that host did not answer (curl returned HTTP 000), and the only Wayback snapshot holds a "Request Rejected ... Bot Defense" page. License and access terms could not be read.
- Feasibility gate:
  - authorship: pass
  - access: pass (arXiv)
  - artifact: fail (no code)
  - data: fail (download and license unverifiable)
  - compute fit: would pass (classic revision-purpose classifiers)
  - scale: not assessed
- Result: fails the gate on data access. Not scored.

## Candidate 2: Revisiting Faithfulness Annotations for Long-form Summaries

- Venue and year: Proceedings of the 20th Linguistic Annotation Workshop (LAW XX), 2026, pages 158 to 172 (DOI 10.18653/v1/2026.law-main.12)
- Authors: Yang Zhong (Pitt CS), Yang Janet Liu (Pitt Linguistics), Diane Litman (Pitt CS and LRDC). Litman is last author with equal senior contribution, per the paper's footnote.
- Open access: https://aclanthology.org/2026.law-main.12.pdf (15 pages)
- Code: https://github.com/cs329yangzhong/faithfulEval4LongSumm, commit 36514bcaeb11dc71da344c55295bfd441247ff61. LICENSE file read: Apache License 2.0.
- Data in the repository:
  - original annotation files (96 StorySumm summaries with 580 sentences, 412 VeriGray summaries, 175 FaRE-Bio summaries)
  - revised annotation files
  - revised labels with error categories
- Upstream data licenses:
  - StorySumm: MIT (LICENSE read at raw.githubusercontent.com/melaniesubbiah/storysumm/main/LICENSE)
  - VeriGray: CC BY-NC-SA 4.0 (Hugging Face tag on Ding-Qiang/veri-gray)
  - FaRE-Bio: CSIRO data collection csiro:6336, license not yet read (open question)
  - The paper says all three are "publicly available for research purposes". No data-use agreement.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: pass. The released JSON and JSONL files are enough to recount the label revisions and their categories. That needs only the Python standard library or pandas.
  - data: pass. The files are public and the repository is 25 MB; the FaRE-Bio license is still to be read.
  - compute fit: pass. Recounting about 4,069 sentence labels takes seconds on a CPU, well under the 15-minute budget per run.
  - scale: pass at full scale. The effect is a count over every released sentence label, so nothing is subsampled.
  - Not reproducible here: Table 4 (balanced accuracy of four LLM checkers with GPT-5 and Gemini-3-Flash). Those runs use paid APIs and their predictions are not in the repository. The DMRST parser and the DESCRIBE tool are outside the reproduced path.
- Substance scores (out of 100): 71
  - scientific value: 20 of 30. A measured label-error rate, 3.4% to 5.4% across 4,069 sentences, on three current benchmarks.
  - centrality: 18 of 25. Annotation reliability for discourse-rich text, which is close to her argument and revision annotation work.
  - headroom: 14 of 20. A cheap classifier could test which sentence features predict a revised label, or whether minority votes predict revisions.
  - scale invariance: 12 of 15. Full scale fits on the laptop.
  - application and fit: 7 of 10.
- Result: passes the gate.

## Chosen paper

Chosen paper: Revisiting Faithfulness Annotations for Long-form Summaries (Zhong, Liu and Litman, LAW 2026). It is the first candidate that passed. Its primary countable result (Table 2: 28 of 580, 69 of 2,044 and 78 of 1,445 sentence labels revised) can be recomputed from public files with pip-only tools in under a minute. Candidate 1 failed because its corpus host could not be reached.
