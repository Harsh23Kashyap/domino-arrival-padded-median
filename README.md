# Arrival-time prediction on the Domino Azure trace: a padded median against the p95 predictor

[Study website](https://harsh23kashyap.github.io/domino-arrival-padded-median/)

This project reruns part of the trace analysis in "Domino: Using Network Measurements to Reduce State Machine Replication Latency in WANs" (Yan, Yang, Wong, CoNEXT 2020) on the authors' released Azure globe probe trace, then tests one change to its arrival-time predictor.

## Question

At equal mean hold time, does a constant pad on the median timestamp offset (B) give fewer late arrivals than Domino's 95th percentile offset predictor (A), both over the same 1 s window?

## Finding

- Cohort: 6 datacenters, 30 ordered pairs. Hour 1 of each pair calibrates the pad; hour 2 evaluates (354,428 to 355,996 probes per pair, 10,657,864 in total).
- B's late rate was lower than A's by more than 1 point on 27 of 30 pairs, higher by more than 1 point on 0 of 30, and within 1 point on 3 of 30. The preregistered target was at least 21 of 30. Sign test over 30 of 30 negative differences: two-sided p = 1.9e-9. Median difference minus 1.69 points (range minus 3.12 to minus 0.38).
- Control: A, the paper's own predictor at its own setting, on the same probes. A's late rate was 5.05% to 6.28% (median 5.42%); B's was 2.76% to 4.92% (median 3.86%). Mean hold time of B stayed within 0.05 ms of A on 28 of 30 pairs.
- Trade-off: the probes B gets wrong are later. P99 lateness of late arrivals was higher for B on 30 of 30 pairs (median 5.81 ms against 5.27 ms).
- Main limit: two hours from one day of one trace; the endpoint is late rate, not commit latency in a running Domino deployment.

FINDINGS.md and CLAIMS.md give the full detail, including what failed.

## What was reproduced, extended and built

- Reproduced (one hour of westus2 to francecentral): the offset predictor gave 94.12% on time and P99 lateness 4.29 ms against 4.36 ms reported. The half-RTT predictor gave P99 0.95 ms against 4.89 ms reported, outside our tolerance; BASELINE_FIDELITY.md records it as an open difference in setup.
- Extended and measured: the padded median against p95 on 30 pairs, sealed in PROTOCOL.md before the run (results/freeze.json), checked by an independent validator and a clean rerun.
- Application: website/ lets a reader pick a pair, compare it with a second pair, and export the pair records.

## How to run

Python 3.13 with uv:

```
cd environment && uv sync && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/fetch_cohort.py      # network, about 10 minutes, writes the cohort to the shared cache
environment/.venv/bin/python scripts/run_extension.py     # about 6 minutes
environment/.venv/bin/python validate/validate_extension.py results/amendment-1-validation-check.json
environment/.venv/bin/python scripts/rerun_clean.py && environment/.venv/bin/python scripts/compare_rerun.py
```

run_extension.py and rerun_clean.py refuse to overwrite an existing summary.json, so the recorded results in results/ stay as first written; to repeat a run, work in a copy without results/extension or results/rerun-extension. The cohort scripts write to and read from `~/workspace/Personal/professor-research/cache/datasets/domino-azure-globe/cohort`; the manifest there carries a sha256 per file.

Site (built here with Node 24.18.0):

```
cd website && npm ci && npm run build && npm run check
npm run preview     # serves website/dist on 127.0.0.1
```

## Evidence labels

- Primary result: actual local execution, separately implemented local validation, clean rerun.
- Baseline: actual local execution on a one-hour slice.
- Site: locally QA checked (40 of 40 checks passed), awaiting deployment.
- The 24 hour reproduction of Tables 2 and 3, the other 3 ideas in IDEAS.md and a replay inside a running Domino deployment: unrun.

## Limits

- One calibration hour and one evaluation hour per pair. The pad is fitted per pair.
- B was worse than A in the high-spread half of windows on 24 of 30 pairs.
- Upstream owd.py advances its window in row order; our code uses send time. 1,846 of 21,318,949 rows are out of send order, and the effect of that difference was not measured.
- Novelty of the constant pad was not searched. 6 of 13 paper pages were read in full.

## Licenses and credits

Our code: MIT (LICENSE). The Domino code (Apache License 2.0) was read, not copied; the trace is the authors' public release with no license stated. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Written by Harsh Kashyap with AI assistance. This is an independent study, not affiliated with or endorsed by the paper's authors or the University of Waterloo.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
