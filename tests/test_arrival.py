import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import arrival  # noqa: E402

MS = arrival.NS_PER_MS


def synthetic(n=300, owd=40 * MS, skew=5 * MS, jitter=None):
    rows = []
    for i in range(n):
        send = i * 10 * MS
        d = owd + (jitter[i] if jitter is not None else 0)
        rows.append((send, send + 2 * owd, send + d + skew))
    return rows


def test_upstream_percentile_matches_ceil_rule():
    assert arrival.upstream_percentile([5, 1, 3, 2, 4], 95) == 5
    assert arrival.upstream_percentile(list(range(1, 101)), 95) == 95
    assert arrival.upstream_percentile(list(range(1, 101)), 50) == 50


def test_offset_learns_constant_skew():
    ontime, late = arrival.predict(synthetic(), "offset", 95.0, 1000)
    assert len(late) == 0 and len(ontime) > 0
    assert np.all(ontime == 0)


def test_halfrtt_misses_skew():
    ontime, late = arrival.predict(synthetic(), "halfrtt", 95.0, 1000)
    assert len(ontime) == 0
    assert np.all(late == 5 * MS - 1)


def test_window_is_causal():
    send, pred, arr = arrival.predictions(synthetic(n=50), "offset", 95.0, 1000)
    assert len(send) < 50
    assert send[0] > 2 * 40 * MS


def test_pad_and_mean_wait_monotone():
    rng = np.random.default_rng(0)
    rows = synthetic(n=400, jitter=rng.integers(0, 3 * MS, 400))
    _, pred, arr = arrival.predictions(rows, "offset", 50.0, 1000)
    waits = [arrival.mean_wait_ns(pred, arr, pad) for pad in range(0, 4 * MS, MS // 2)]
    assert waits == sorted(waits)
    target = arrival.mean_wait_ns(pred, arr, MS)
    pad = arrival.match_pad(pred, arr, target)
    assert pad <= MS and arrival.mean_wait_ns(pred, arr, pad) >= target


def test_summary_counts():
    s = arrival.summary(np.array([0, 2 * MS]), np.array([MS]))
    assert s["late_n"] == 1 and s["ontime_n"] == 2
    assert abs(s["late_rate_pct"] - 33.3333) < 1e-3
    assert abs(s["mean_wait_ms"] - 2 / 3) < 1e-3


def test_extension_sign_test():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
    import run_extension
    assert abs(run_extension.sign_test_two_sided(30, 30) - 2 / 2**30) < 1e-15
    assert run_extension.sign_test_two_sided(15, 30) == 1.0
    assert run_extension.sign_test_two_sided(21, 30) < 0.05 < run_extension.sign_test_two_sided(20, 30)
