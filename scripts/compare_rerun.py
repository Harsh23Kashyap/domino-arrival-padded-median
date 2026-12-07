"""Compare results/rerun-extension against results/extension by PROTOCOL.md Rerun tolerance (exact) and write results/rerun.json."""
import glob
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(PKG, "results", "extension")
B = os.path.join(PKG, "results", "rerun-extension")
OUT = os.path.join(PKG, "results", "rerun.json")


def flatten(d, prefix=""):
    out = {}
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            out.update(flatten(v, key))
        else:
            out[key] = v
    return out


def main():
    if os.path.exists(OUT):
        sys.exit("refusing to overwrite results/rerun.json")
    names_a = sorted(os.path.basename(f) for f in glob.glob(os.path.join(A, "*.json")))
    names_b = sorted(os.path.basename(f) for f in glob.glob(os.path.join(B, "*.json")))
    diffs, compared = [], set()
    if names_a != names_b:
        diffs.append({"field": "file set", "original": names_a, "rerun": names_b})
    for n in sorted(set(names_a) & set(names_b)):
        fa = flatten(json.load(open(os.path.join(A, n))))
        fb = flatten(json.load(open(os.path.join(B, n))))
        for k in sorted(set(fa) | set(fb)):
            compared.add(("summary.json:" if n == "summary.json" else "<pair>.json:") + k)
            if fa.get(k) != fb.get(k):
                diffs.append({"field": f"{n}:{k}", "original": fa.get(k), "rerun": fb.get(k)})
    pa = sorted(json.loads(x)["pair"] for x in open(os.path.join(A, "progress.jsonl")) if x.strip())
    pb = sorted(json.loads(x)["pair"] for x in open(os.path.join(B, "progress.jsonl")) if x.strip())
    compared.add("progress.jsonl:pair set")
    if pa != pb:
        diffs.append({"field": "progress.jsonl pair set", "original": len(pa), "rerun": len(pb)})
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from environment/uv.lock, no rebuild); python -B -I, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, UV_NO_CACHE=1; same cohort files (sha256 in manifest.json)",
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 UV_NO_CACHE=1 <pkg>/environment/.venv/bin/python -B -I <pkg>/scripts/with_receipt.py <pkg>/results/receipts/rerun-extension.json.gz 3600 -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 <pkg>/environment/.venv/bin/python -B -I <pkg>/scripts/rerun_clean.py",
            "<pkg>/environment/.venv/bin/python -B <pkg>/scripts/compare_rerun.py",
        ],
        "methods_rerun": ["A_p95 (control, p95 offset predictor)", "B_p50pad (p50 offset plus calibrated pad)", "pad fit on calibration hour", "mechanism split", "summary and sign test"],
        "output_dir": "results/rerun-extension",
        "compared": sorted(compared),
        "excluded_fields": ["timings (none are stored in the compared files)"],
        "tolerances": {"all fields": "exact equality (PROTOCOL.md Rerun tolerance: deterministic runner)"},
        "pairs_compared": len([n for n in names_a if n != "summary.json"]),
        "matched": not diffs,
        "differences": diffs,
    }
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "fields": len(rec["compared"]), "pairs": rec["pairs_compared"], "differences": len(diffs)}))


if __name__ == "__main__":
    main()
