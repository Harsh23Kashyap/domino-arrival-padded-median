# Findings

Paper: Domino (Yan, Yang, Wong, CoNEXT 2020). Data: the authors' released Azure globe probe trace, 6 datacenters, 30 ordered pairs. For each pair, hour 1 is calibration and hour 2 is evaluation (354,428 to 355,996 evaluation probes per pair, 10,657,864 in total). Evidence label for the run: actual local execution, with a separately implemented local validation and a clean rerun.

## Primary result

Question: at equal mean hold time, does a constant pad on the median timestamp offset (B) give fewer late arrivals than Domino's 95th percentile offset predictor (A), both over the same 1 s window?

- B's late rate was lower than A's by more than 1 point on 27 of 30 pairs. No pair was higher by more than 1 point. 3 of 30 were within 1 point (minus 0.38, minus 0.89 and minus 0.90 points). The preregistered target was at least 21 of 30, so it was met.
- All 30 of 30 differences were negative. Two-sided sign test p = 1.9e-9.
- Median difference, B minus A: minus 1.69 points (range minus 3.12 to minus 0.38).
- Late rate per pair: A 5.05% to 6.28% (median 5.42%), B 2.76% to 4.92% (median 3.86%).

## Control

A is the paper's own predictor at its own setting (p95, 1 s window), on the same probes. Its on-time rate on the evaluation hour was 93.72% to 94.95% across the 30 pairs. The paper reports 93.86% to 94.86% over 24 hours; 5 of our 30 one-hour values fall just outside that range.

Hold time stayed matched: the mean hold time of B was within 0.05 ms of A on 28 of 30 pairs (at least 21 were required), so the late-rate gain is not explained by B holding probes longer. The 2 pairs outside were eastasia to southeastasia (B 0.058 ms shorter) and southeastasia to eastasia (B 0.825 ms shorter). The fitted pad was 0.20 ms to 0.31 ms (median 0.24 ms).

## Mechanism and trade-off

- The gain came from windows where the p95 minus p50 spread was low. In the low-spread half of windows, B's late rate was lower by a median of 3.63 points. In the high-spread half it was higher by a median of 0.37 points, and B was worse there on 24 of 30 pairs. The gain was larger in the low-spread half on 30 of 30 pairs.
- B's late arrivals were later. The P99 lateness of late arrivals was higher for B than for A on 30 of 30 pairs (median 5.81 ms against 5.27 ms). On southeastasia to eastasia it was 146.0 ms against 52.8 ms. So B trades fewer late probes for a worse tail among the probes that are late.

## Validation and rerun

- An independent validator (validate/validate_extension.py, no import of the producer code) recomputed all 30 of 30 pairs from the raw cohort files: 60 of 60 file hashes matched, counts, pads, rates, hold times, P99 and the summary matched, and it rejected 6 of 6 planted corruptions.
- A clean rerun into a separate directory matched the first run exactly on 32 field paths over 30 pair files plus the summary, with 0 differences.

## What failed

- The first validation record failed one check. It assumed each raw hour file is in send order. The files are not: 1,846 of 21,318,949 rows follow a row with a later send time. AMENDMENT-1.md changed the validator check only; no producer code or result changed. The first record is kept.
- Baseline: the half-RTT predictor's P99 lateness on our one-hour slice of westus2 to francecentral was 0.95 ms against 4.89 ms reported in Table 2, outside our tolerance. This is a difference in setup (one hour against the paper's 24 hours), not a test of the paper; clock skew drifts over a day and one hour may not stand for it, but we did not test that. The offset predictor, which is the control here, reproduced within tolerance on the same slice: 94.12% on time and P99 4.29 ms against 4.36 ms reported.

## Limits

- One calibration hour and one evaluation hour per pair, from one day of one trace. The pad is fitted per pair and may need refitting as the network changes.
- The endpoint is late rate at matched mean hold time. It does not measure end-to-end commit latency in a running Domino deployment.
- Our sealed runner and validator use a send-time window. Upstream owd.py advances its window in row order, so on the 1,846 out-of-order rows the two can differ. The size of that difference was not measured.
- Novelty of the constant-pad idea was not searched.
- Reading was partial: 6 of 13 paper pages read in full, 7 skimmed.

## Unrun

- The 24 hour reproduction of Tables 2 and 3 on all pairs.
- The other 3 candidate ideas in IDEAS.md.
- A measurement of how often the row-order window of upstream owd.py differs from the send-time window.
- Replaying B inside a running Domino deployment.
