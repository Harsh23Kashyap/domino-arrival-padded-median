"""Sealed extension: p95 offset against median offset plus a calibrated constant pad, per ordered pair."""
import glob
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.expanduser("~/workspace/Personal/professor-research/toolkit"))

import arrival  # noqa: E402
from prt import integrity  # noqa: E402

COHORT = os.path.expanduser("~/workspace/Personal/professor-research/cache/datasets/domino-azure-globe/cohort")


MIN_PROBES = 300_000


def late_pct(pred, arr, pad=0):
    return 100.0 * float(np.mean(pred + pad < arr))


def one_pair(pair):
    cal = arrival.load(os.path.join(COHORT, f"{pair}.hour1.txt"))
    ev = arrival.load(os.path.join(COHORT, f"{pair}.hour2.txt"))
    if min(len(cal), len(ev)) < MIN_PROBES:
        return None
    _, c95, carr = arrival.predictions(cal, "offset", 95.0, 1000)
    _, c50, _ = arrival.predictions(cal, "offset", 50.0, 1000)
    pad = arrival.match_pad(c50, carr, arrival.mean_wait_ns(c95, carr))
    _, e95, earr = arrival.predictions(ev, "offset", 95.0, 1000)
    _, e50, _ = arrival.predictions(ev, "offset", 50.0, 1000)
    spread = e95 - e50
    low = spread <= np.median(spread)
    a_on, a_late = arrival.split(e95, earr)
    b_on, b_late = arrival.split(e50, earr, pad)
    return {
        "pair": pair, "pad_ms": pad / 1e6, "eval_probes": int(len(earr)),
        "A_p95": arrival.summary(a_on, a_late), "B_p50pad": arrival.summary(b_on, b_late),
        "late_diff_pct": late_pct(e50, earr, pad) - late_pct(e95, earr),
        "wait_diff_ms": (arrival.mean_wait_ns(e50, earr, pad) - arrival.mean_wait_ns(e95, earr)) / 1e6,
        "mechanism_low_spread_diff_pct": late_pct(e50[low], earr[low], pad) - late_pct(e95[low], earr[low]),
        "mechanism_high_spread_diff_pct": late_pct(e50[~low], earr[~low], pad) - late_pct(e95[~low], earr[~low]),
    }


def sign_test_two_sided(k, n):
    tail = sum(math.comb(n, i) for i in range(max(k, n - k), n + 1)) / 2**n
    return min(1.0, 2 * tail)


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    out_dir = os.path.join(PKG, "results", "extension")
    if os.path.exists(os.path.join(out_dir, "summary.json")):
        sys.exit("refusing to overwrite results/extension/summary.json")
    pairs = sorted(os.path.basename(p)[: -len(".hour2.txt")] for p in glob.glob(os.path.join(COHORT, "*.hour2.txt")))
    rows, excluded = [], []
    for pair in pairs:
        r = one_pair(pair)
        if r is None:
            excluded.append(pair)
            continue
        with integrity.open_new(os.path.join(out_dir, f"{pair}.json")) as f:
            json.dump(r, f, indent=1)
        integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {"pair": pair, "done": True})
        rows.append(r)
    d = [r["late_diff_pct"] for r in rows]
    w = [r["wait_diff_ms"] for r in rows]
    wins = sum(x < -1.0 for x in d)
    losses = sum(x > 1.0 for x in d)
    summary = {
        "pairs": len(rows), "excluded": excluded, "threshold_pairs": math.ceil(0.7 * len(rows)), "late_diff_median_pct": float(np.median(d)), "wait_diff_median_ms": float(np.median(w)),
        "wins_below_minus1": wins, "losses_above_plus1": losses, "ties_within_1": len(rows) - wins - losses,
        "sign_test_p_two_sided": sign_test_two_sided(sum(x < 0 for x in d), sum(x != 0 for x in d)),
        "pairs_wait_within_0p05ms": sum(abs(x) <= 0.05 for x in w),
    }
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
