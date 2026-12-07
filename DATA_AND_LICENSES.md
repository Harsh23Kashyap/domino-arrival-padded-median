# Data and licenses

| Item | Source | License | In this package |
|---|---|---|---|
| Azure globe probe trace, 6 datacenters, 24 h | https://rgw.cs.uwaterloo.ca/BERNARD-domino/trace-azure-globe-6dc-24h-202005170045-202005180045.tar.gz (4,612,923,788 bytes) | none stated | Not included. Hours 1 and 2 of 30 pairs are extracted to the shared cache by scripts/fetch_cohort.py; manifest.json there lists a sha256 per file. Only derived per-pair statistics are in results/. |
| Domino paper, CoNEXT 2020 | https://cs.uwaterloo.ca/~bernard/2020-domino-conext.pdf, DOI 10.1145/3386367.3431291 | ACM copyright | Not included; cited only. |
| Domino code | https://github.com/xnyan/domino at 24eec3bed5b9a0354c1863b64b3a6e2ddc1dadba | Apache License 2.0 | Not included. Read for definitions; our code reimplements the trace analysis. |
| Our code (src, scripts, tests, validate, website) | this package | MIT (LICENSE) | Included. |
| Python packages numpy 2.3.5, pytest 8.4.2 | PyPI, pinned in environment/uv.lock | BSD-3-Clause, MIT | Installed by uv, not vendored. |
| Vite, TypeScript | npm, pinned in website/package-lock.json | MIT | Development dependencies, not shipped in dist/. |

Because the trace states no license, this package republishes no raw trace rows, only counts, rates and percentiles computed from it, with a link to the authors' release.
