"""Clean rerun of the sealed extension into results/rerun-extension/ using the sealed one_pair and summary rules."""
import glob
import json
import math
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_extension as rx  # noqa: E402

OUT = os.path.join(PKG, "results", "rerun-extension")


def main():
    problems = rx.integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    if os.path.exists(os.path.join(OUT, "summary.json")):
        sys.exit("refusing to overwrite results/rerun-extension/summary.json")
    os.makedirs(OUT, exist_ok=True)
    pairs = sorted(os.path.basename(p)[: -len(".hour2.txt")] for p in glob.glob(os.path.join(rx.COHORT, "*.hour2.txt")))
    rows, excluded = [], []
    for pair in pairs:
        r = rx.one_pair(pair)
        if r is None:
            excluded.append(pair)
            continue
        with rx.integrity.open_new(os.path.join(OUT, f"{pair}.json")) as f:
            json.dump(r, f, indent=1)
        rx.integrity.append_progress(os.path.join(OUT, "progress.jsonl"), {"pair": pair, "done": True})
        rows.append(r)
    d = [r["late_diff_pct"] for r in rows]
    w = [r["wait_diff_ms"] for r in rows]
    wins = sum(x < -1.0 for x in d)
    losses = sum(x > 1.0 for x in d)
    summary = {
        "pairs": len(rows), "excluded": excluded, "threshold_pairs": math.ceil(0.7 * len(rows)), "late_diff_median_pct": float(np.median(d)), "wait_diff_median_ms": float(np.median(w)),
        "wins_below_minus1": wins, "losses_above_plus1": losses, "ties_within_1": len(rows) - wins - losses,
        "sign_test_p_two_sided": rx.sign_test_two_sided(sum(x < 0 for x in d), sum(x != 0 for x in d)),
        "pairs_wait_within_0p05ms": sum(abs(x) <= 0.05 for x in w),
    }
    with rx.integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
