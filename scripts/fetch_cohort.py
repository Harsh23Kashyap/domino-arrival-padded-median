"""Stream the released trace once and keep hours 1 and 2 (by send time) of every ordered pair."""
import hashlib
import json
import os
import sys
import tarfile
import urllib.request

URL = ("https://rgw.cs.uwaterloo.ca/BERNARD-domino/"
       "trace-azure-globe-6dc-24h-202005170045-202005180045.tar.gz")
OUT = os.path.expanduser("~/workspace/Personal/professor-research/cache/datasets/domino-azure-globe/cohort")
HOUR_NS = 3600 * 10**9


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest_path = os.path.join(OUT, "manifest.json")
    if os.path.exists(manifest_path):
        sys.exit(f"refusing to overwrite {manifest_path}")
    manifest = {"url": URL, "files": {}}
    with urllib.request.urlopen(URL, timeout=120) as resp, tarfile.open(fileobj=resp, mode="r|gz") as tar:
        for member in tar:
            if not member.isfile() or not member.name.endswith(".log.txt"):
                continue
            pair = os.path.basename(member.name)[: -len(".log.txt")]
            f = tar.extractfile(member)
            handles, t0 = {}, None
            for raw in f:
                line = raw.decode()
                if line.startswith("#"):
                    continue
                send = int(line.split()[0])
                t0 = send if t0 is None else t0
                hour = (send - t0) // HOUR_NS + 1
                if hour > 2:
                    break
                if hour not in handles:
                    handles[hour] = open(os.path.join(OUT, f"{pair}.hour{hour}.txt"), "x")
                handles[hour].write(line)
            for hour, h in handles.items():
                h.close()
                path = h.name
                manifest["files"][os.path.basename(path)] = hashlib.sha256(open(path, "rb").read()).hexdigest()
            print(pair, sorted(handles), flush=True)
    with open(manifest_path, "x") as m:
        json.dump(manifest, m, indent=1)


if __name__ == "__main__":
    main()
