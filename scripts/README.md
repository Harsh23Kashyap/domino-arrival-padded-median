# scripts

- `fetch_cohort.py`: streams the released trace once and writes hours 1 and 2 of all 30 pairs, plus manifest.json with sha256, to the shared cache. Needs network.
- `run_baseline.py`, `power_check.py`: the one-hour baseline and the power check.
- `run_extension.py`: the sealed primary run into results/extension. Refuses to overwrite summary.json.
- `rerun_clean.py`, `compare_rerun.py`: the clean rerun into results/rerun-extension and its field-by-field comparison.
- `with_receipt.py`: wraps a command and writes a gzip receipt to results/receipts.
