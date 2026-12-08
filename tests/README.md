# tests

`test_analysis.py`: 9 unit tests covering unigram precision, the Mantel-Haenszel rate ratio, verdict bands, the halves split, released totals, the category pattern and the runner's refusals (invalid seal, existing output).

```
PYTHONPATH=<toolkit dir> environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```
