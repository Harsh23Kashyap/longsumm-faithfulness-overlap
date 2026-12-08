# scripts

- `run_primary.py <out dir>`: the sealed primary run. Refuses to overwrite an existing output directory.
- `baseline_recount.py`: recounts Table 2 revisions into results/baseline/. Writes to a fixed path and refuses to overwrite, so it cannot be rerun into a new directory yet.
- `power_check.py`: the StorySumm development slice power check behind results/dev/power_check.json.

Run them with environment/.venv/bin/python and `PYTHONPATH` set to the toolkit directory (they import `prt.integrity`).
