# Gap

## Demonstrated

The Domino paper (CoNEXT 2020) shows on one 24 hour Azure probe trace (6 datacenters, 30 ordered pairs, one probe per 10 ms per pair) that the 95th percentile of the timestamp offset (server clock minus client send time) over the last 1 s predicts request arrival well: 93.86% to 94.86% of probes arrive by the predicted time across pairs (Section 3), and the P99 lateness of the remaining probes is at most 6.24 ms (Table 3). The half-RTT predictor, which ignores clock skew, has P99 lateness above 2 s for one pair (Table 2). The paper assumes loosely synchronized clocks and lightly loaded VMs.

## Reproducible here

The released trace and Apache-2.0 analysis scripts make the offset and half-RTT predictors reproducible on a CPU in seconds per pair-hour. A 60 MB range download gives the first 5 hours of one pair (WA to PR). The whole 4.6 GB tarball can be streamed once to cut 2 hours from each of the 30 pairs.

## Weakness

The paper treats the percentile as the only knob: the late rate is set by the chosen percentile (Fig. 3 lies near the diagonal), and the cost of that choice, the time an early request is held until its predicted arrival, is not reported. A percentile adds a margin equal to the window's own spread, which may spend hold time unevenly. The paper's own fix for lateness is a fixed 8 ms pad on top of p95 (Section 5.4), without a comparison at equal hold time. One trace, one provider, one day.

## Prior work

In the pages read, the paper compares only percentiles and window sizes for the offset method, plus the half-RTT control. It does not compare a center estimate plus a constant pad against a percentile at matched hold time. No literature search was run at quick depth, so later work that may do this is not known.

## Outcomes

- Useful: at matched mean hold time on a calibration hour, the median plus pad predictor has a late rate at least 1 point lower than p95 on most of the 30 pairs in the next hour, or at least 1 point higher (either direction tells a DFP designer which margin to use).
- Tie: per-pair differences within plus or minus 1 point on most pairs.
- Failure: the calibrated pad does not keep hold time matched on the evaluation hour (more than 0.05 ms apart on most pairs), so the late-rate comparison is confounded.
