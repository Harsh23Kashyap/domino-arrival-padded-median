# Environment

Setup on a fresh machine:

1. Install uv (https://docs.astral.sh/uv/).
2. `cd environment && uv sync` installs Python 3.13 with numpy 2.3.5 and pytest 8.4.2 from uv.lock into environment/.venv.
3. Development slice: `curl -r 0-62914559 -o head60MB.tar.gz.part <trace URL in FEASIBILITY.md>`, then decompress the partial stream and keep probes from the first hour by send time of westus2-francecentral.log.txt. Check the sha256 values in FEASIBILITY.md.
4. Evaluation cohort (needs network and about 15 minutes): `environment/.venv/bin/python scripts/fetch_cohort.py` streams the whole tarball once and writes hours 1 and 2 of every pair with a manifest.
5. Tests: `environment/.venv/bin/python -m pytest -q tests`.

Data goes in the shared cache directory, never in the package.
