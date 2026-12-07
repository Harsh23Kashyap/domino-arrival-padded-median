"""Run one command through prt.integrity.run_with_receipt: with_receipt.py <receipt.json.gz> <timeout_s> -- <cmd...>"""
import os
import sys

sys.path.insert(0, os.path.expanduser("~/workspace/Personal/professor-research/toolkit"))
from prt import integrity  # noqa: E402

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    receipt, timeout = sys.argv[1], int(sys.argv[2])
    cmd = sys.argv[4:] if sys.argv[3] == "--" else sys.argv[3:]
    r = integrity.run_with_receipt(cmd, receipt, cwd=PKG, timeout=timeout)
    sys.stdout.write(r["stdout"])
    sys.stderr.write(r["stderr"])
    print(f"returncode={r['returncode']} timed_out={r['timed_out']} seconds={r['seconds']}", flush=True)
    sys.exit(0 if r["returncode"] == 0 else 1)


if __name__ == "__main__":
    main()
