# Data and licenses

| Item | Source | Version | License | Where it is used |
|---|---|---|---|---|
| Our code (src/, scripts/, validate/, tests/, website/ source) | this project | this package | MIT (LICENSE) | everything we wrote |
| faithfulEval4LongSumm annotations | https://github.com/cs329yangzhong/faithfulEval4LongSumm | commit 36514bcaeb11dc71da344c55295bfd441247ff61 | Apache 2.0 (LICENSE read) | input to every analysis; cloned to private/repo, not redistributed |
| StorySumm annotations | https://github.com/melaniesubbiah/storysumm | LICENSE read 2026-12-05 | MIT | development slice only |
| VeriGray annotations | https://huggingface.co/datasets/Ding-Qiang/veri-gray | dataset card read 2026-12-05 | CC BY-NC-SA 4.0 | evaluation stratum; the site shows 34 redacted sentences from it, non-commercially, with attribution |
| FaRE-Bio annotations | included in the faithfulEval4LongSumm release | same commit | upstream license not read | evaluation stratum; public files hold counts only, no FaRE-Bio text |
| Paper | https://aclanthology.org/2026.law-main.12.pdf | DOI 10.18653/v1/2026.law-main.12 | ACL Anthology open access; license not checked | method and reported numbers; the PDF stays in private/ |

## What is redistributed

- Counts, ratios and hashes in results/ and the site data.
- 34 VeriGray summary sentences on the site, with emails, phone numbers and runs of two or more capitalised words redacted (31 places).
- No raw annotation file, no FaRE-Bio or StorySumm text, no paper PDF.

## Input checks

The sha256 of each of the 4 input files is listed in FEASIBILITY.md and checked by validate/validate_primary.py before it counts anything.
