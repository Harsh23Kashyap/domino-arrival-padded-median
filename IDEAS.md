# Ideas

## Candidates

1. Median offset plus a constant pad, calibrated on one hour to the p95 predictor's mean hold time, compared with p95 on the next hour. Chosen.
2. A skew-corrected half-RTT control: estimate a per-pair skew from the offset and RTT, to separate how much of the Table 2 gap is clock skew and how much is path asymmetry.
3. Route-change behaviour: late rate and lateness of p95 in the minutes around the VA to NSW RTT step near minute 700 (Fig. 1c).
4. Window and percentile trade-off on all 30 pairs instead of VA to WA only (Fig. 3).

The standard asks for five candidates; quick depth allowed at least 2, and 4 are listed.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the Domino paper itself, which compares percentiles and window sizes (Fig. 3) and suggests a fixed 8 ms pad over p95 (Section 5.4), but does not compare a center estimate plus pad with a percentile at equal hold time.

## Chosen hypothesis

Mechanism: a percentile spends margin in proportion to the spread of offsets inside each 1 s window. On the development hour that spread (p95 minus p50) has a median of 0.18 ms and a coefficient of variation of 4.5, so most windows are narrow and a few are very wide. A constant pad spends the same margin in every window, so at equal mean hold time it should cover more probes in narrow windows and fewer in wide ones.

Prediction: median plus calibrated pad gives a lower late rate than p95 on the evaluation hour of most pairs, and the gain sits in the low-spread half of windows. These outcomes can be told apart: a gain concentrated in high-spread windows, a tie, or a loss would each contradict the mechanism.
