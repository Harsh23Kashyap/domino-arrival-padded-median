"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
PAIR_FIELDS = ("late_rate_pct", "mean_wait_ms", "late_p99_ms", "late_median_ms", "ontime_n", "late_n")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    results = os.path.join(PKG, "results")
    # A record superseded under a written amendment is replaced by its successor; the successor must pass.
    superseded = {s["record"]: s["superseded_by"] for s in load("results/validation-disposition.json")["superseded"]}
    validations = [f for f in sorted(os.listdir(results)) if f.endswith("-validation.json") and f not in superseded]
    assert validations, "no validation results"
    for name in validations:
        rec = load(f"results/{name}")
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    validated = set(load("results/amendment-1-validation.json")["inputs"])

    claims = load("claims.json")["claims"]
    summary = load("results/extension/summary.json")
    pairs = []
    for name in sorted(os.listdir(os.path.join(results, "extension"))):
        if name in ("summary.json", "progress.jsonl") or not name.endswith(".json"):
            continue
        rel = f"results/extension/{name}"
        assert rel in validated, f"{rel} is not covered by the validation"
        p = load(rel)
        pairs.append({
            "pair": p["pair"],
            "source": rel,
            "source_sha256": sha256(os.path.join(PKG, rel)),
            "pad_ms": p["pad_ms"],
            "eval_probes": p["eval_probes"],
            "A": {k: p["A_p95"][k] for k in PAIR_FIELDS},
            "B": {k: p["B_p50pad"][k] for k in PAIR_FIELDS},
            "late_diff_pct": p["late_diff_pct"],
            "wait_diff_ms": p["wait_diff_ms"],
            "low_spread_diff_pct": p["mechanism_low_spread_diff_pct"],
            "high_spread_diff_pct": p["mechanism_high_spread_diff_pct"],
        })
    assert len(pairs) == summary["pairs"], "pair count differs from summary.json"
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "summary": summary,
        "pairs": pairs,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(pairs), "pairs")


if __name__ == "__main__":
    main()
