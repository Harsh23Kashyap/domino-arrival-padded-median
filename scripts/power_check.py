"""Discriminating-power check on the development slice (WA to PR, first hour only)."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.expanduser("~/workspace/Personal/professor-research/toolkit"))

import arrival  # noqa: E402
from prt import integrity  # noqa: E402

SLICE = os.path.expanduser(
    "~/workspace/Personal/professor-research/cache/datasets/domino-azure-globe/westus2-francecentral.hour1.txt")
BLOCK_NS = 600 * 10**9


def late_rate(pred, arr, pad=0):
    return 100.0 * float(np.mean(pred + pad < arr))


def main():
    out_path = os.path.join(PKG, "results", "power-check.json")
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    rows = arrival.load(SLICE)
    send, p95, arr = arrival.predictions(rows, "offset", 95.0, 1000)
    send50, p50, arr50 = arrival.predictions(rows, "offset", 50.0, 1000)
    assert np.array_equal(send, send50) and np.array_equal(arr, arr50)
    block = (send - send[0]) // BLOCK_NS
    calib = block < 3
    pad = arrival.match_pad(p50[calib], arr[calib], arrival.mean_wait_ns(p95[calib], arr[calib]))
    diffs, per_block = [], []
    for b in range(6):
        m = block == b
        a, bb = late_rate(p95[m], arr[m]), late_rate(p50[m], arr[m], pad)
        per_block.append({"block": b, "probes": int(m.sum()), "late_p95_pct": round(a, 4),
                          "late_p50pad_pct": round(bb, 4),
                          "wait_p95_ms": round(arrival.mean_wait_ns(p95[m], arr[m]) / 1e6, 4),
                          "wait_p50pad_ms": round(arrival.mean_wait_ns(p50[m], arr[m], pad) / 1e6, 4)})
        diffs.append(bb - a)
    spread = (p95 - p50) / 1e6
    sd = float(np.std(diffs[3:], ddof=1))
    result = {
        "slice_sha256": integrity.sha256_file(SLICE), "probes_predicted": int(len(send)),
        "ordering_late_rate_pct": {"p50": round(late_rate(p50, arr), 4), "p95": round(late_rate(p95, arr), 4)},
        "pad_ms_matched_on_blocks_0_2": round(pad / 1e6, 4),
        "blocks": per_block,
        "eval_blocks_3_5_mean_diff_pct": round(float(np.mean(diffs[3:])), 4),
        "eval_blocks_sd_diff_pct": round(sd, 4),
        "spread_p95_minus_p50_ms": {"median": round(float(np.median(spread)), 4),
                                    "p90": round(float(np.percentile(spread, 90)), 4),
                                    "cv": round(float(np.std(spread) / np.mean(spread)), 4)},
    }
    with integrity.open_new(out_path) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
