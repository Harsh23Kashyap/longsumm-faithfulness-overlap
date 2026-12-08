# Environment

Setup on a fresh machine (macOS or Linux, uv installed):

```
git clone https://github.com/cs329yangzhong/faithfulEval4LongSumm private/repo
git -C private/repo checkout 36514bcaeb11dc71da344c55295bfd441247ff61
cd environment
uv sync --frozen
cd ..
PYTHONPATH=<toolkit dir> environment/.venv/bin/python -m pytest -q tests
```

- The clone goes to `private/repo` at the package root. Set `RELABEL_REPO` to read it from somewhere else.
- Check the input files against the sha256 table in FEASIBILITY.md before running anything.
- `<toolkit dir>` is the directory that contains the `prt` module. The runners import `prt.integrity` to check the seal and to refuse overwrites.
- No GPU, network or API key is used.
