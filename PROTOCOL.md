# Protocol: median offset plus a calibrated pad against the p95 offset predictor

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal` (results/freeze.json). Only the development slice (WA to PR, hour 1) has been analysed; see results/exposure-ledger.md.

## Question

At equal mean hold time, does a constant pad on the median timestamp offset give fewer late arrivals than Domino's 95th percentile offset over a 1 s window?

## Hypothesis

Yes. A percentile spends margin in proportion to each window's spread, which is narrow in most windows and very wide in a few (development hour: median p95 minus p50 spread 0.18 ms, coefficient of variation 4.5). A constant pad spends the same margin everywhere, so at equal mean hold time it covers more probes, and the gain sits in the low-spread windows.

## Data

The authors' released Azure globe trace (6 datacenters, 24 hours from 2020-05-17 00:45, one probe per 10 ms per ordered pair), URL and sizes in FEASIBILITY.md. scripts/fetch_cohort.py streams the tarball once and keeps hours 1 and 2 by send time of each member, recording sha256 per file in cache/datasets/domino-azure-globe/cohort/manifest.json.

## Evaluation cohort

Rule fixed now: every ordered pair found in the tarball (30 expected). For each pair, hour 1 is calibration only and hour 2 is evaluation. The development slice was WA to PR hour 1 only, and that hour is calibration in the cohort, so no evaluation hour has been seen.

Size: the precision floor is a per-pair standard error of the late-rate difference of at most 0.25 points. On the development hour the 10 minute block differences had a standard deviation of 0.20 points (3 evaluation blocks), so one evaluation hour (6 blocks) gives about 0.20 / sqrt(6) = 0.08 points, which clears the floor; one hour per pair is the smallest unit the cohort can use. A two-sided sign test with every pair concordant reaches p below 0.05 from 6 pairs, but between-pair spread is unknown from one pair, so all 30 pairs are kept; the cost is minutes.

## Methods

- A (control): Domino offset predictor, p95 of (server clock minus send time) over probes received in the last 1000 ms before the send time, as in owd.py `owd_diff_timeoffset`; src/arrival.py `predictions(rows, "offset", 95.0, 1000)`.
- B (extension): the same window with p50, plus a constant pad. The pad is the smallest integer ns whose mean hold time on the calibration hour reaches A's mean hold time on that hour (`match_pad`).
- Hold time per probe: max(predicted minus actual arrival, 0); mean hold time is its mean over all predicted probes.
- Late: actual arrival after predicted arrival (plus pad for B).
- Runner: scripts/run_extension.py, which checks the seal, refuses to overwrite results/extension/summary.json, writes one JSON per pair with exclusive create and appends progress to results/extension/progress.jsonl. Deterministic, no seeds.

## Control

A, the paper's own predictor at its own setting, given the same data and the same 1 s window. It is the strongest equally informed control, since both use only probes received before the send time. B gets one extra calibrated number per pair (the pad), fitted on a different hour.

## Primary endpoint

Per pair, late-rate difference on the evaluation hour, B minus A, in percentage points. Target: B lower by more than 1 point on at least 21 of 30 pairs (two-sided sign test p below 0.05 at n = 30).

Development-slice discriminating-power check (results/power-check.json, pad 0.23 ms fitted on minutes 0 to 30, evaluated on minutes 30 to 60 of the same hour): A late 5.49% to 6.16% per 10 minute block, B 2.85% to 3.12%, mean difference minus 2.85 points with block standard deviation 0.20 points. The design also shows the paper's ordering that the late rate follows the percentile: 50.77% late at p50 and 5.88% at p95 on the hour. A 1 point threshold is therefore resolvable at the cohort size. This is one pair and the same hour, so it is not evidence for the hypothesis.

## Analysis plan

- Independent unit: the ordered pair. Probes inside a pair are clustered in time and are not treated as independent.
- Test: two-sided sign test on the sign of the per-pair difference (pairs with a difference of exactly 0 dropped).
- Minimum detectable effect: 1 point per pair, against a per-pair standard error of about 0.08 points (development estimate).
- Discordant-pair floor: at least 21 of 30 pairs in one direction beyond 1 point for a directional result.
- Equivalence margin for a tie: plus or minus 1 point on at least 21 of 30 pairs.
- Confound guard: hold time must stay matched on the evaluation hour, within 0.05 ms on at least 21 of 30 pairs (on the development hour B held 0.03 to 0.04 ms longer per block). If not, the late-rate result is reported as confounded by hold time.
- Inconclusive: neither 21 wins, 21 losses nor 21 ties.

## Secondary measures

- Mechanism check: per pair, the late-rate difference B minus A split by windows with p95 minus p50 spread at or below the evaluation-hour median and above it. The hypothesis predicts the gain is larger in the low-spread half on most pairs.
- P99 lateness of late arrivals for A and B (Table 3 style), median and mean hold time, the fitted pad per pair.
- A's correct prediction rate per pair against the paper's 93.86% to 94.86% range.

## Costs

One streaming download of 4.6 GB (estimated 15 minutes), about 1.3 GB of cohort files in the shared cache, an estimated 6 minutes of CPU for the runner. Run through `python3 -m prt heavy`.

## Rerun tolerance

The runner is deterministic, so a clean rerun on the same cohort files must give identical per-pair late rates, pads and summary counts. Any difference is a failure to investigate.

## Failure handling

- A pair file missing or under 300,000 probes in an hour: the pair is excluded and listed, and the 21-pair thresholds scale to 70% of the pairs that remain.
- Download failure: retry once; if it fails again, stop and record the run as unrun.
- Crash mid-run: keep the partial outputs and log, write AMENDMENT-1.md, rerun into a new directory.

## Validation scope

A separately implemented validator, written by a different agent from the raw cohort files, PROTOCOL.md and the paper's definition, should recompute A's late rate and P99 lateness on at least 3 pairs and B's late rate with the reported pad. The validator must not import src/arrival.py.

## Unrun

- `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/fetch_cohort.py`
- `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The 24 hour reproduction of Tables 2 and 3 on all pairs, and candidates 2 to 4 in IDEAS.md.
