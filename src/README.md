# src

- `analysis.py`: faithful cohort, overlap halves, Mantel-Haenszel rate ratio and the verdict bands, as sealed in PROTOCOL.md.
- `relabel.py`: reads the original and revised annotation files from private/repo (or `RELABEL_REPO`), joins them sentence by sentence and computes unigram precision against the source.

Both files are sealed (results/freeze.json). Do not edit them; a change needs an amendment file.
