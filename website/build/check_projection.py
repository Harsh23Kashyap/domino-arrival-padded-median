"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    if data["summary"] != load("results/extension/summary.json"):
        problems.append("summary differs from results/extension/summary.json")
    for p in data["pairs"]:
        raw = load(p["source"])
        if hashlib.sha256(open(os.path.join(PKG, p["source"]), "rb").read()).hexdigest() != p["source_sha256"]:
            problems.append(f"{p['pair']}: source hash differs")
        expect = {"pair": raw["pair"], "pad_ms": raw["pad_ms"], "eval_probes": raw["eval_probes"],
                  "late_diff_pct": raw["late_diff_pct"], "wait_diff_ms": raw["wait_diff_ms"],
                  "low_spread_diff_pct": raw["mechanism_low_spread_diff_pct"],
                  "high_spread_diff_pct": raw["mechanism_high_spread_diff_pct"]}
        for k, v in expect.items():
            if p[k] != v:
                problems.append(f"{p['pair']}: {k} differs")
        for side, key in (("A", "A_p95"), ("B", "B_p50pad")):
            for k, v in p[side].items():
                if raw[key][k] != v:
                    problems.append(f"{p['pair']}: {side}.{k} differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['pairs'])} pairs, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
