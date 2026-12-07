# Amendment 1: validator split check

Date: 2026-12-02. Scope: validate/validate_extension.py only. No sealed file, producer code or result changed.

## What failed

The first validation record, results/extension-validation.json, failed one check: "hour 1 calibration strictly before hour 2 evaluation". The check required each raw hour file to be in send order. The raw files are not. Across the 60 cohort files, 1,846 of 21,318,949 rows follow a row with a later send time (australiaeast-eastasia: 11 of 355,288 hour 1 rows, 7 of 355,287 hour 2 rows).

All other checks in that record passed: 60 of 60 cohort hashes, exact probe counts and integer ns pads on 30 of 30 pairs, rates, hold times, P99 and median lateness, identities and summary counts. All 6 planted corruptions were rejected.

## Fix

The split check now uses the minimum and maximum send time of each hour file. Out-of-order rows are reported as a count. They do not change predictions, because the window is defined by send time (probes received in the 1000 ms before each send), not by row order.

## New record

results/amendment-1-validation.json, same validator with the fix, run through prt heavy: passed, 30 of 30 pairs, all 6 corruptions rejected. results/validation-disposition.json names it as superseding the first record. The first record is kept unedited.

## Note for later stages

Upstream owd.py advances its window pointers in row order and never moves them back. On an out-of-order row it can include probes received after that row's send time. The sealed runner and this validator both use the send-time window from PROTOCOL.md, so on those rows they can differ from upstream owd.py. Not measured.
