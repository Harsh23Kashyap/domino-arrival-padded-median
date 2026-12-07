"""Independent validator for results/extension.

Written from PROTOCOL.md, the raw cohort files and the paper's offset predictor
definition (owd.py owd_diff_timeoffset with common.py percentile, nearest rank, for the
predictor; common.py cal_stats, numpy linear percentile, for reported P99 and median).
It does not import the producer code in src/ or scripts/.

Usage: python validate/validate_extension.py [out.json]
"""
import copy
import glob
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COHORT = os.path.expanduser("~/workspace/Personal/professor-research/cache/datasets/domino-azure-globe/cohort")
RES = os.path.join(PKG, "results", "extension")
DCS = ["australiaeast", "eastasia", "eastus2", "francecentral", "southeastasia", "westus2"]
WINDOW_NS = 1000 * 1_000_000
TOL_PCT = 1e-9
TOL_MS_ROUNDED = 1.5e-4


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(path):
    with open(path) as f:
        lines = [ln for ln in f if ln.strip() and not ln.startswith("#")]
    a = np.array(" ".join(lines).split(), dtype=np.int64).reshape(-1, 3)
    return a  # columns: send clock, reply receipt clock, server clock


def nearest_rank(sorted_vals, n, p):
    k = np.ceil(n * p / 100.0).astype(np.int64) - 1
    return sorted_vals[np.arange(len(n)), k]


def predict(a, ps):
    """Offset predictor per probe in send order; returns mask of predicted probes, {p: predicted arrival}, actual."""
    send, arr = a[:, 0], a[:, 2]
    order = np.argsort(a[:, 1], kind="stable")
    rev = a[order, 1]
    off = (a[order, 2] - a[order, 0])
    s = np.searchsorted(rev, send - WINDOW_NS, side="left")
    e = np.searchsorted(rev, send, side="left")
    n = e - s
    keep = n > 0
    s, e, n = s[keep], e[keep], n[keep]
    out = {p: np.empty(len(n), dtype=np.int64) for p in ps}
    width = int(n.max())
    step = 20000
    for lo in range(0, len(n), step):
        hi = min(lo + step, len(n))
        idx = s[lo:hi, None] + np.arange(width)[None, :]
        valid = idx < e[lo:hi, None]
        vals = np.where(valid, off[np.minimum(idx, len(off) - 1)], np.iinfo(np.int64).max)
        vals.sort(axis=1)
        for p in ps:
            out[p][lo:hi] = nearest_rank(vals, n[lo:hi], p)
    return keep, {p: send[keep] + out[p] for p in ps}, arr[keep]


def hold_sum(pred, arr):
    return int(np.maximum(pred - arr, 0).sum())


def fit_pad(p50, arr, target_sum):
    """Smallest integer ns pad with mean hold of p50 + pad at least the target mean hold (sums, same n)."""
    lo, hi = 0, int(max(1, (arr - p50).max()))
    while hold_sum(p50 + hi, arr) < target_sum:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if hold_sum(p50 + mid, arr) >= target_sum:
            hi = mid
        else:
            lo = mid + 1
    return lo


def stats(pred, arr):
    late = arr > pred
    lateness = np.sort(arr[late] - pred[late])
    slack = pred[~late] - arr[~late]
    m = len(lateness)
    # Reported statistics follow upstream common.py cal_stats: numpy linear percentile on float64.
    p99 = float(np.percentile(lateness.astype(np.float64), 99)) if m else None
    med = float(np.median(lateness.astype(np.float64))) if m else None
    return {
        "ontime_n": int((~late).sum()), "late_n": int(m),
        "late_rate_pct": 100.0 * m / len(arr),
        "mean_wait_ms": float(np.maximum(pred - arr, 0).mean()) / 1e6,
        "ontime_mean_slack_ms": float(slack.mean()) / 1e6,
        "late_p99_ms": None if p99 is None else p99 / 1e6,
        "late_median_ms": None if med is None else med / 1e6,
    }


def recompute_pair(pair):
    cal = load(os.path.join(COHORT, f"{pair}.hour1.txt"))
    ev = load(os.path.join(COHORT, f"{pair}.hour2.txt"))
    _, cp, carr = predict(cal, (50.0, 95.0))
    pad = fit_pad(cp[50.0], carr, hold_sum(cp[95.0], carr))
    _, ep, earr = predict(ev, (50.0, 95.0))
    a = stats(ep[95.0], earr)
    b = stats(ep[50.0] + pad, earr)
    spread = ep[95.0] - ep[50.0]
    low = spread <= np.median(spread)

    def rate(pred, mask):
        return 100.0 * float(np.mean(pred[mask] < earr[mask]))
    return {
        "pair": pair, "pad_ns": pad, "eval_probes": int(len(earr)), "A": a, "B": b,
        "late_diff_pct": b["late_rate_pct"] - a["late_rate_pct"],
        "wait_diff_ms": b["mean_wait_ms"] - a["mean_wait_ms"],
        "mech_low": rate(ep[50.0] + pad, low) - rate(ep[95.0], low),
        "mech_high": rate(ep[50.0] + pad, ~low) - rate(ep[95.0], ~low),
        "split": {"cal_first_send": int(cal[:, 0].min()), "cal_last_send": int(cal[:, 0].max()),
                  "ev_first_send": int(ev[:, 0].min()), "ev_last_send": int(ev[:, 0].max()),
                  "out_of_order_sends": int((np.diff(cal[:, 0]) < 0).sum() + (np.diff(ev[:, 0]) < 0).sum()),
                  "cal_rows": int(len(cal)), "ev_rows": int(len(ev))},
    }


def sign_p(k, n):
    tail = sum(math.comb(n, i) for i in range(max(k, n - k), n + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def summarize(diffs, waits):
    wins = sum(x < -1.0 for x in diffs)
    losses = sum(x > 1.0 for x in diffs)
    return {"pairs": len(diffs), "threshold_pairs": math.ceil(0.7 * len(diffs)),
            "wins_below_minus1": wins, "losses_above_plus1": losses, "ties_within_1": len(diffs) - wins - losses,
            "late_diff_median_pct": float(np.median(diffs)), "wait_diff_median_ms": float(np.median(waits)),
            "sign_test_p_two_sided": sign_p(sum(x < 0 for x in diffs), sum(x != 0 for x in diffs)),
            "pairs_wait_within_0p05ms": sum(abs(x) <= 0.05 for x in waits)}


def close(a, b, tol):
    return a is not None and b is not None and abs(a - b) <= tol


def check_records(records, summary, recomputed, expected_pairs):
    """All checks of reported records against independent recomputation. Returns list of (name, ok, detail)."""
    out = []
    names = sorted(records)
    out.append(("pair membership equals 30 ordered pairs of 6 datacenters",
                names == expected_pairs and all(records[p].get("pair") == p for p in names),
                f"{len(names)} records, {len(expected_pairs)} expected"))
    bad_counts, bad_pad, bad_metrics, bad_ident = [], [], [], []
    for p in names:
        r, v = records[p], recomputed.get(p)
        if v is None:
            bad_counts.append(p)
            continue
        if r.get("eval_probes") != v["eval_probes"]:
            bad_counts.append(p)
        if round(r["pad_ms"] * 1e6) != v["pad_ns"]:
            bad_pad.append(p)
        for key, vk in (("A_p95", "A"), ("B_p50pad", "B")):
            rr, vv = r[key], v[vk]
            if rr["ontime_n"] != vv["ontime_n"] or rr["late_n"] != vv["late_n"]:
                bad_counts.append(f"{p}:{key}")
            for m in ("late_rate_pct", "mean_wait_ms", "ontime_mean_slack_ms", "late_p99_ms", "late_median_ms"):
                if not close(rr[m], vv[m], TOL_MS_ROUNDED):
                    bad_metrics.append(f"{p}:{key}:{m}")
            if rr["ontime_n"] + rr["late_n"] != r["eval_probes"]:
                bad_ident.append(f"{p}:{key}:ontime+late")
            if not close(rr["late_rate_pct"], 100.0 * rr["late_n"] / r["eval_probes"], TOL_MS_ROUNDED):
                bad_ident.append(f"{p}:{key}:rate")
        for m, vm, tol in (("late_diff_pct", "late_diff_pct", TOL_PCT), ("wait_diff_ms", "wait_diff_ms", 1e-9),
                           ("mechanism_low_spread_diff_pct", "mech_low", TOL_PCT),
                           ("mechanism_high_spread_diff_pct", "mech_high", TOL_PCT)):
            if not close(r[m], v[vm], tol):
                bad_metrics.append(f"{p}:{m}")
        if not close(r["late_diff_pct"], r["B_p50pad"]["late_rate_pct"] - r["A_p95"]["late_rate_pct"], 2e-4):
            bad_ident.append(f"{p}:diff identity")
    out.append(("probe counts (eval probes, on time, late) match raw recomputation exactly", not bad_counts, ",".join(bad_counts) or "all match"))
    out.append(("fitted pad (integer ns) matches independent fit on calibration hour", not bad_pad, ",".join(bad_pad) or "all match"))
    out.append(("rates, hold times, P99 lateness, differences, mechanism split match recomputation", not bad_metrics, ",".join(bad_metrics[:10]) or "all match"))
    out.append(("identities: on time + late = probes, rate = late/probes, diff = B minus A", not bad_ident, ",".join(bad_ident[:10]) or "all hold"))
    rep = summarize([records[p]["late_diff_pct"] for p in names], [records[p]["wait_diff_ms"] for p in names])
    mism = [k for k, v in rep.items() if not (close(summary.get(k), v, 1e-12) if isinstance(v, float) else summary.get(k) == v)]
    out.append(("summary.json counts recomputed from per-pair records", not mism, ",".join(mism) or "all match"))
    if all(p in recomputed for p in expected_pairs):
        ind = summarize([recomputed[p]["late_diff_pct"] for p in expected_pairs], [recomputed[p]["wait_diff_ms"] for p in expected_pairs])
        mism2 = [k for k, v in ind.items() if not (close(summary.get(k), v, 1e-9) if isinstance(v, float) else summary.get(k) == v)]
        out.append(("summary.json counts recomputed from raw data", not mism2, ",".join(mism2) or "all match"))
    return out


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension-validation.json")
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    expected = sorted(f"{a}-{b}" for a in DCS for b in DCS if a != b)
    inputs = {}
    for f in sorted(glob.glob(os.path.join(RES, "*.json"))) + [os.path.join(RES, "progress.jsonl")]:
        inputs[os.path.relpath(f, PKG)] = sha256(f)
    manifest = json.load(open(os.path.join(COHORT, "manifest.json")))
    checks = []
    bad_hash = [n for n, h in manifest["files"].items() if sha256(os.path.join(COHORT, n)) != h]
    checks.append(("cohort file sha256 matches manifest", not bad_hash and len(manifest["files"]) == 60,
                   f"{len(manifest['files']) - len(bad_hash)} of {len(manifest['files'])} files match"))
    records = {}
    for f in glob.glob(os.path.join(RES, "*.json")):
        if os.path.basename(f) != "summary.json":
            r = json.load(open(f))
            records[r["pair"]] = r
    summary = json.load(open(os.path.join(RES, "summary.json")))
    prog = [json.loads(ln)["pair"] for ln in open(os.path.join(RES, "progress.jsonl")) if ln.strip()]
    checks.append(("progress.jsonl lists each pair once", sorted(prog) == expected, f"{len(prog)} lines, {len(set(prog))} unique"))
    recomputed = {}
    for p in expected:
        recomputed[p] = recompute_pair(p)
        print(p, recomputed[p]["pad_ns"], round(recomputed[p]["late_diff_pct"], 4), flush=True)
    # Raw files are not strictly in send order (a few probes per hour), so the split is checked on min and max send time.
    sp = [p for p in expected if not (recomputed[p]["split"]["ev_first_send"] > recomputed[p]["split"]["cal_last_send"]
          and recomputed[p]["split"]["cal_last_send"] - recomputed[p]["split"]["cal_first_send"] < 3600 * 10 ** 9
          and recomputed[p]["split"]["ev_last_send"] - recomputed[p]["split"]["ev_first_send"] < 3600 * 10 ** 9
          and min(recomputed[p]["split"]["cal_rows"], recomputed[p]["split"]["ev_rows"]) >= 300_000)]
    checks.append(("split: hour 1 calibration strictly before hour 2 evaluation, each under 1 h, at least 300,000 probes", not sp,
                   ",".join(sp) or f"{len(expected)} of {len(expected)} pairs"))
    ooo = sum(recomputed[p]["split"]["out_of_order_sends"] for p in expected)
    rows = sum(recomputed[p]["split"]["cal_rows"] + recomputed[p]["split"]["ev_rows"] for p in expected)
    checks.append(("note: out-of-order send times in raw files (window uses send time, so order does not change predictions)", True,
                   f"{ooo} of {rows} rows follow a later send time"))
    checks += check_records(records, summary, recomputed, expected)

    def rejected(recs, summ):
        return not all(ok for _, ok, _ in check_records(recs, summ, recomputed, expected))
    corr = []
    r1 = copy.deepcopy(records)
    a, b = expected[0], expected[1]
    r1[a], r1[b] = {**r1[b], "pair": a}, {**r1[a], "pair": b}
    corr.append({"name": "reorder: swap the results of two pairs", "rejected": rejected(r1, summary)})
    r2 = copy.deepcopy(records)
    r2[a]["B_p50pad"]["late_n"] += 1
    corr.append({"name": "score change: one more late probe for B on one pair", "rejected": rejected(r2, summary)})
    r2b = copy.deepcopy(records)
    r2b[a]["late_diff_pct"] -= 0.01
    corr.append({"name": "score change: late-rate difference lowered by 0.01 point", "rejected": rejected(r2b, summary)})
    r3 = copy.deepcopy(records)
    del r3[expected[-1]]
    corr.append({"name": "membership change: drop one pair", "rejected": rejected(r3, summary)})
    r4 = copy.deepcopy(records)
    r4[a]["A_p95"], r4[a]["B_p50pad"] = r4[a]["B_p50pad"], r4[a]["A_p95"]
    corr.append({"name": "label flip: swap A and B on one pair", "rejected": rejected(r4, summary)})
    s5 = dict(summary, wins_below_minus1=summary["wins_below_minus1"] + 1)
    corr.append({"name": "summary count change: wins plus one", "rejected": rejected(records, s5)})
    ind = summarize([recomputed[p]["late_diff_pct"] for p in expected], [recomputed[p]["wait_diff_ms"] for p in expected])
    result = {
        "validator": "validate/validate_extension.py",
        "inputs": inputs,
        "cohort_manifest": os.path.relpath(os.path.join(COHORT, "manifest.json"), os.path.dirname(PKG)),
        "scope": f"{len(expected)} of {len(expected)} ordered pairs recomputed from raw hour 1 and hour 2 files",
        "passed": all(ok for _, ok, _ in checks) and all(c["rejected"] for c in corr),
        "checks": [{"name": n, "ok": bool(ok), "detail": d} for n, ok, d in checks],
        "corruption_tests": corr,
        "recomputed": {"primary_endpoint": ind["wins_below_minus1"], "primary_endpoint_definition":
                       "pairs with B minus A late rate below minus 1 point on the evaluation hour", **ind},
    }
    with open(out_path, "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: result[k] for k in ("passed", "recomputed")}, indent=1))
    for c in result["checks"]:
        print(("PASS " if c["ok"] else "FAIL ") + c["name"] + ": " + c["detail"])
    for c in corr:
        print(("REJECTED " if c["rejected"] else "ACCEPTED ") + c["name"])


if __name__ == "__main__":
    main()
