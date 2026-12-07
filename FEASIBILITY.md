# Feasibility

Checked 2026-12-02 on the CPU-only Apple laptop.

## Tools

- Python 3.13.14 (uv-managed), uv 0.11.31, numpy 2.3.5, pytest 8.4.2. Lockfile: environment/uv.lock.
- Install commands used: `cd environment && uv lock && uv sync`.

## Inputs

- Trace tarball https://rgw.cs.uwaterloo.ca/BERNARD-domino/trace-azure-globe-6dc-24h-202005170045-202005180045.tar.gz, 4,612,923,788 bytes. Only bytes 0 to 62,914,559 were downloaded (`curl -r 0-62914559`), sha256 74d2b36ef63d72e936a4ff3f605543ac7870add5ae663e0fa67650141727bfb5, stored in the shared cache at cache/datasets/domino-azure-globe/head60MB.tar.gz.part. It holds the first member, westus2-francecentral.log.txt, up to about 5.6 hours.
- Development slice cut from it: westus2-francecentral.hour1.txt, 356,259 probes, sha256 37a35d8c3ed4ebf09707186869194671f706eef26242c47e998c89505723510d.
- Code reference: https://github.com/xnyan/domino at 24eec3bed5b9a0354c1863b64b3a6e2ddc1dadba (Apache-2.0), kept in private/domino-src. The package code in src/ is a separate Python 3 reimplementation.

## Preflight

- Range download of 60 MB took 12.3 s, about 5 MB/s, so the full tarball stream for the cohort is estimated at about 15 minutes (estimate, not measured).
- Baseline on one pair-hour: about 3 s per predictor (receipt results/baseline/receipt.json.gz, 6.3 s for two predictors). The extension runs 4 predictor passes per pair on 2 hours, so 30 pairs is estimated at about 6 minutes.
- Cohort disk: 2 hours per pair is about 43 MB, so 30 pairs is about 1.3 GB in the shared cache, under the 3 GB package limit because it stays out of the package.
- Tests: `environment/.venv/bin/python -m pytest -q tests` gives 7 passed.
