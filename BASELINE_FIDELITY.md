# Baseline fidelity

Written on 2026-12-02 before the baseline ran. The Verdict section was added after the run.

## Reported

All from the Domino paper (CoNEXT 2020, DOI 10.1145/3386367.3431291), arrival-time prediction at the 95th percentile with a 1 s window, 24 hours of the released Azure globe trace:

- Section 3 text: correct prediction rate from 93.86% (NSW to PR) to 94.86% (SG to HK) across ordered pairs.
- Table 3 (page 7), P99 misprediction of late arrivals with the timestamp-offset method, WA to PR: 4.36 ms.
- Table 2 (page 7), P99 misprediction with the half-RTT method, WA to PR: 4.89 ms.
- Reported ordering for this pair: offset method below half-RTT (4.36 ms against 4.89 ms).

The authors release the raw trace and the analysis scripts but no output tables or logs, so this baseline reruns the analysis on a slice. Nothing is retrained.

## Ours

- Pair: WA to PR (westus2-francecentral), the first member of the released tarball and the only pair reachable with a 60 MB range download.
- Slice: the first hour by send time, 356,259 probes, against about 8.6 million probes over 24 hours in the paper. This is the development slice.
- Code: a Python 3 reimplementation (src/arrival.py) of `owd_diff_timeoffset` and `owd_diff` from trace/azure/fig/owd.py, with the same causal window (only probes received before the send time count), the same `sorted(x)[ceil(n*p/100)-1]` percentile and numpy's linear percentile for the P99 of late arrivals, as in common.py `cal_stats`. Python 2 integer division in `predict_rt / 2 + 1` is kept as `// 2 + 1`.
- The window restarts at the slice start, so the first second of the slice has fewer than 100 probes per window.

## Tolerance

Set before running:

- Correct prediction rate (offset method): within 92.0% to 96.0%. The paper's cross-pair range is 93.86% to 94.86%, widened by about 1 point each side for a 1 hour slice.
- P99 misprediction, offset method: within 2.18 ms to 6.54 ms (4.36 ms plus or minus 50%), because the P99 of about 18,000 late arrivals in one hour can move far from the 24 hour value.
- P99 misprediction, half-RTT method: within 2.45 ms to 7.34 ms (4.89 ms plus or minus 50%).
- Ordering: offset P99 below half-RTT P99 is expected but not required to pass, because the reported gap for this pair is 0.53 ms, inside the slice noise allowed above. A flipped ordering is recorded as a discrepancy.

## Verdict

Run on 2026-12-02 (actual local execution, results/baseline/baseline.json, receipt results/baseline/receipt.json.gz). The same numbers came back from a rerun after a refactor of src/arrival.py (results/baseline-rerun/baseline.json, receipt results/receipts/baseline-rerun.json.gz).

- Offset method, correct prediction rate: 335,285 of 356,245 predicted probes on time, 94.12%. Within tolerance (92.0% to 96.0%) and inside the paper's 93.86% to 94.86% range.
- Offset method, P99 lateness: 4.29 ms against 4.36 ms reported. Within tolerance.
- Half-RTT method, P99 lateness: 0.95 ms against 4.89 ms reported. Outside tolerance (2.45 ms to 7.34 ms). Its late rate is 23.12% (82,378 of 356,245), against 5.88% for the offset method.
- Ordering: on P99 lateness the ordering is flipped (half-RTT 0.95 ms below offset 4.29 ms). On late rate the offset method is far better (5.88% against 23.12%), which matches the paper's argument that half-RTT misses the clock skew.

Decision: the offset predictor, which is the control and the base of the extension, is reproduced within tolerance on this slice. The half-RTT P99 is not reproduced. A likely reason, not tested: half-RTT lateness depends on clock skew, which drifts over 24 hours, so one hour does not stand for the day. The extension does not use the half-RTT predictor, so this discrepancy does not block it; it is recorded as an open discrepancy.
