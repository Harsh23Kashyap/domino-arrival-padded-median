# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are relative to this package.

## C1

B's late rate was lower than A's by more than 1 point on 27 of 30 pairs, with no pair higher by more than 1 point and 3 of 30 within 1 point.

- Label: actual local execution
- Evidence: results/extension/summary.json#/wins_below_minus1, results/extension/summary.json#/losses_above_plus1, results/extension/summary.json#/ties_within_1
- Display values: 27, 30, 1, 0, 3

## C2

All 30 of 30 differences were negative; two-sided sign test p = 1.9e-9.

- Label: actual local execution
- Evidence: results/extension/summary.json#/sign_test_p_two_sided
- Display values: 30, 1.9e-9

## C3

Median difference, B minus A: minus 1.69 points (range minus 3.12 to minus 0.38).

- Label: actual local execution
- Evidence: results/extension/summary.json#/late_diff_median_pct, results/extension/
- Display values: 1.69, 3.12, 0.38

## C4

Late rate per pair: A 5.05% to 6.28% (median 5.42%), B 2.76% to 4.92% (median 3.86%).

- Label: actual local execution
- Evidence: results/extension/
- Display values: 5.05%, 6.28%, 5.42%, 2.76%, 4.92%, 3.86%

## C5

A's on-time rate on the evaluation hour was 93.72% to 94.95% across the 30 pairs, against 93.86% to 94.86% reported over 24 hours; 5 of 30 fall just outside that range.

- Label: actual local execution
- Evidence: results/extension/, BASELINE_FIDELITY.md
- Display values: 93.72%, 94.95%, 30, 93.86%, 94.86%, 24, 5

## C6

B's mean hold time was within 0.05 ms of A's on 28 of 30 pairs (at least 21 required).

- Label: actual local execution
- Evidence: results/extension/summary.json#/pairs_wait_within_0p05ms
- Display values: 0.05, 28, 30, 21

## C7

The fitted pad was 0.20 ms to 0.31 ms (median 0.24 ms).

- Label: actual local execution
- Evidence: results/extension/
- Display values: 0.20, 0.31, 0.24

## C8

In low-spread windows B's late rate was lower by a median of 3.63 points; in high-spread windows it was higher by a median of 0.37 points and worse on 24 of 30 pairs.

- Label: actual local execution
- Evidence: results/extension/
- Display values: 3.63, 0.37, 24, 30

## C9

P99 lateness of late arrivals was higher for B than for A on 30 of 30 pairs (median 5.81 ms against 5.27 ms).

- Label: actual local execution
- Evidence: results/extension/
- Display values: 99, 30, 5.81, 5.27

## C10

An independent validator recomputed 30 of 30 pairs from raw files, matched 60 of 60 file hashes and rejected 6 of 6 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/amendment-1-validation.json, results/validation-disposition.json, AMENDMENT-1.md
- Display values: 30, 60, 6

## C11

A clean rerun matched the first run on 32 field paths over 30 pair files plus the summary, with 0 differences.

- Label: clean rerun
- Evidence: results/rerun.json
- Display values: 32, 30, 0

## C12

The offset predictor reproduced on one hour of westus2 to francecentral: 94.12% on time and P99 4.29 ms against 4.36 ms reported.

- Label: actual local execution
- Evidence: results/baseline/baseline.json, BASELINE_FIDELITY.md
- Display values: 94.12%, 99, 4.29, 4.36

## C13

The half-RTT P99 on the same hour was 0.95 ms against 4.89 ms reported, a difference in setup (one hour against 24 hours) that we did not explain.

- Label: actual local execution
- Evidence: results/baseline/baseline.json, BASELINE_FIDELITY.md
- Display values: 99, 0.95, 4.89, 24

## C14

Evaluation used 30 ordered pairs, one calibration hour and one evaluation hour each, 10,657,864 evaluation probes in total.

- Label: actual local execution
- Evidence: results/extension/, results/receipts/fetch-cohort.json.gz
- Display values: 30, 10,657,864

