# Feasibility

## Tools

- Python 3.13.14 (CPython chosen by uv), uv 0.11.31 (Homebrew).
- Only third-party dependency: pytest 8.3.4 (with packaging 26.4 and pluggy 1.7.0 resolved by uv). The analysis itself uses the standard library.
- Lockfile: environment/uv.lock, sha256 ccf2b573867f7ce9db9b2ef1a9e540e329463f4f4eb2de4d7e3dc7f84361bab8.

## Install commands used

```
cd environment
uv lock
uv sync
```

## Pinned inputs

Repository https://github.com/cs329yangzhong/faithfulEval4LongSumm at commit 36514bcaeb11dc71da344c55295bfd441247ff61 (Apache 2.0), cloned to private/repo. Files read, with sha256:

| File | sha256 |
|---|---|
| datasets/original_annot/FAREBIO_claim_data.jsonl | 6e4e2e34593337fa3efc4becfa21ad456bf120293d271c02889faf8a7d854e7e |
| datasets/original_annot/storysumm_w_subj.json | 59ee145974481f8971d09ba4b9c988c7e2880339518c5d110d7e6b6c5a75ef7d |
| datasets/original_annot/verigray.jsonl | a9a4582e1eb96c83bd99c60ba909ee7cea3806b5c67ea735ab2dcc92d68afd39 |
| datasets/revised_annot/revised_storysumm_w_subj.json | 47d47017c5c3cb4ecc242d1b834938dbae5b52fcfb258df6ee84f1eebf550d90 |
| datasets/revised_annot/revised_verigray.jsonl | 964e100bd5fdd3fb8951e225aa068645cd3d7c2d58fa5238c335c244e76364d7 |
| revised_label/farebio_annotated_result.jsonl | 6d340973c3bb7f56b1e26075af8cfe6897467d667de1c37149124ed20b23143d |
| revised_label/storysumm_annotated_result.jsonl | 50a5fc9c64baaf0492c0ff075cd72b8f8289ca8316850b0cd7ff9bfd1df83cc0 |
| revised_label/verigray_annotated_result.jsonl | b38dd8c23718aaa29251df3077429c114da6e9ace2706be6ebdde60eb7bbcbc6 |

The data stays in private/repo because the VeriGray part is CC BY-NC-SA 4.0 and the FaRE-Bio license is still unread; public files hold counts only.

## Preflight

- tests/test_analysis.py: 6 passed, 2 skipped (the two seal tests skip before a seal exists), 0.09 s.
- Baseline recount: 0.154 s on CPU. The sealed analysis reads the same files and adds one token pass per sentence, so it should take seconds.
- Disk: the repository is about 25 MB; nothing is downloaded beyond it.
- No network, credentials or model calls are needed after the clone.
