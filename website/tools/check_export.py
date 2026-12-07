"""Check an exported evidence record against data.json, claims.json and the results files it came from.

Usage, from the package folder: python3 website/tools/check_export.py <export.json>
Exit 0 when every check passes, 1 otherwise.
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA_CANDIDATES = ("website/dist/data.json", "website/public/data.json")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def check_pair(rec, problems, tag):
    raw = load(rec["source"])
    if hashlib.sha256(open(os.path.join(PKG, rec["source"]), "rb").read()).hexdigest() != rec["source_sha256"]:
        problems.append(f"{tag}: {rec['source']} hash differs")
    if raw["pair"] != rec["pair"] or raw["pad_ms"] != rec["pad_ms"] or raw["late_diff_pct"] != rec["late_diff_pct"]:
        problems.append(f"{tag}: pair, pad or difference differs from {rec['source']}")
    for side, key in (("A", "A_p95"), ("B", "B_p50pad")):
        for k, v in rec[side].items():
            if raw[key][k] != v:
                problems.append(f"{tag}: {side}.{k} differs from {rec['source']}")


def main(path):
    exp = json.load(open(path))
    problems = []
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "selected", "compared"):
        if key not in exp:
            problems.append(f"missing {key}")
    if problems:
        return problems
    data = next((load(r) for r in DATA_CANDIDATES if os.path.exists(os.path.join(PKG, r))), None)
    if data is None:
        return ["no data.json found; run npm run build in website/"]
    if exp["data_sha256"] != data["data_sha256"] or exp["package_version"] != data["package_version"]:
        problems.append("data hash or package version does not match data.json")
    known = {c["id"] for c in load("claims.json")["claims"]}
    problems += [f"unknown claim id {c}" for c in exp["claim_ids"] if c not in known]
    check_pair(exp["selected"], problems, "selected")
    check_pair(exp["compared"], problems, "compared")
    return problems


if __name__ == "__main__":
    found = main(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
