# Exposure ledger

What was looked at before the seal, so evaluation data stays unseen.

| Date | Data | What was computed | Used for |
|---|---|---|---|
| 2026-12-02 | WA to PR (westus2-francecentral), hour 1 by send time, 356,259 probes, sha256 37a35d8c... | p95 offset and half-RTT summaries (results/baseline, results/baseline-rerun) | Baseline fidelity |
| 2026-12-02 | same hour 1 | p50 and p95 offset predictions, pad matched on minutes 0 to 30, late rate per 10 minute block (results/power-check.json) | Discriminating-power check and hypothesis |

Hours 2 to 5 of WA to PR were written to the shared cache by the slicing step (row counts printed only: 356,003, 356,048, 356,204, 356,365). No statistic was computed on them. No other pair was opened.
