"""Baseline on the development slice: offset and half-RTT methods at p95, 1 s window."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.expanduser("~/workspace/Personal/professor-research/toolkit"))

import arrival  # noqa: E402
from prt import integrity  # noqa: E402

CACHE = os.path.expanduser("~/workspace/Personal/professor-research/cache/datasets/domino-azure-globe")
SLICE = os.path.join(CACHE, "westus2-francecentral.hour1.txt")


def main(out_dir):
    out_path = os.path.join(PKG, out_dir, "baseline.json")
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    rows = arrival.load(SLICE)
    result = {"slice": os.path.basename(SLICE), "slice_sha256": integrity.sha256_file(SLICE),
              "probes": len(rows), "p": 95.0, "window_ms": 1000, "methods": {}}
    for method in ("offset", "halfrtt"):
        t = time.time()
        result["methods"][method] = arrival.summary(*arrival.predict(rows, method, 95.0, 1000))
        result["methods"][method]["seconds"] = round(time.time() - t, 2)
    with integrity.open_new(out_path) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/baseline")
