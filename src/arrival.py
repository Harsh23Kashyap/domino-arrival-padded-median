"""Arrival-time prediction on the Domino Azure probe trace.

Python 3 reimplementation of the window logic in trace/azure/fig/owd.py and the
percentile in common.py (https://github.com/xnyan/domino@24eec3bed5b9a0354c1863b64b3a6e2ddc1dadba,
Apache-2.0). Records are (SendTime, RevTime, ServerClockTime) in ns.
"""
import math

import numpy as np

NS_PER_MS = 1_000_000


def load(path):
    rows = []
    with open(path) as f:
        for line in f:
            if line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) == 3:
                rows.append((int(parts[0]), int(parts[1]), int(parts[2])))
    return rows


def upstream_percentile(values, p):
    return sorted(values)[int(math.ceil(len(values) * p / 100.0)) - 1]


def predictions(rows, method="offset", p=95.0, window_ms=1000):
    """Return (send, predicted, arrival) int64 arrays for every probe with a non-empty window.

    method "offset": send + p-th percentile of (server clock - send) in the window (Table 3).
    method "halfrtt": send + p-th percentile RTT // 2 + 1 (Table 2 control, no skew correction).
    """
    by_send = sorted(rows, key=lambda r: r[0])
    by_rev = sorted(rows, key=lambda r: r[1])
    rev_clock = [r[1] for r in by_rev]
    if method == "offset":
        rev_val = [r[2] - r[0] for r in by_rev]
    elif method == "halfrtt":
        rev_val = [r[1] - r[0] for r in by_rev]
    else:
        raise ValueError(method)
    w = window_ms * NS_PER_MS
    sends, preds, arrivals = [], [], []
    s = e = 0
    n = len(rev_clock)
    for send, _, arrival in by_send:
        while s < n and rev_clock[s] + w < send:
            s += 1
        while e < n and rev_clock[e] < send:
            e += 1
        if e <= s:
            continue
        q = upstream_percentile(rev_val[s:e], p)
        sends.append(send)
        preds.append(send + (q if method == "offset" else q // 2 + 1))
        arrivals.append(arrival)
    return np.array(sends, np.int64), np.array(preds, np.int64), np.array(arrivals, np.int64)


def split(predicted, arrival, pad_ns=0):
    """Split into (ontime_slack_ns, late_ns); on time means predicted + pad >= arrival."""
    diff = predicted + pad_ns - arrival
    return diff[diff >= 0], -diff[diff < 0]


def predict(rows, method="offset", p=95.0, window_ms=1000, pad_ns=0):
    _, pred, arr = predictions(rows, method, p, window_ms)
    return split(pred, arr, pad_ns)


def mean_wait_ns(predicted, arrival, pad_ns=0):
    """Mean over all probes of max(predicted + pad - arrival, 0): the hold time an early request pays."""
    return float(np.maximum(predicted + pad_ns - arrival, 0).mean())


def match_pad(predicted, arrival, target_wait_ns, lo=0, hi=200 * NS_PER_MS):
    """Smallest integer pad (ns) whose mean wait reaches the target; mean wait never falls as the pad grows."""
    while lo < hi:
        mid = (lo + hi) // 2
        if mean_wait_ns(predicted, arrival, mid) >= target_wait_ns:
            hi = mid
        else:
            lo = mid + 1
    return lo


def summary(ontime, late):
    """Upstream cal_stats percentiles (numpy linear), reported in ms."""
    n_on, n_late = len(ontime), len(late)
    out = {
        "ontime_n": n_on,
        "late_n": n_late,
        "late_rate_pct": round(100.0 * n_late / (n_on + n_late), 4) if n_on + n_late else None,
        "ontime_mean_slack_ms": round(float(np.mean(ontime)) / NS_PER_MS, 4) if n_on else None,
        "mean_wait_ms": round(float(np.sum(ontime)) / (n_on + n_late) / NS_PER_MS, 4) if n_on + n_late else None,
    }
    if n_late:
        arr = np.array(late, dtype=np.float64)
        out["late_p99_ms"] = round(float(np.percentile(arr, 99)) / NS_PER_MS, 4)
        out["late_median_ms"] = round(float(np.median(arr)) / NS_PER_MS, 4)
    else:
        out["late_p99_ms"] = out["late_median_ms"] = None
    return out
