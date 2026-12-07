# Paper selection

Speed-first shortlist of 2 candidates, checked in the order below on 2026-12-02. The first one failed the feasibility gate; the second passed and is chosen. No paper was named or offered by the professor.

Gate: CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment under about 15 minutes per run (30 minutes with the clean rerun), no live network measurement, no compile-from-source toolchain, no wall-clock timing study.

## Candidate 1: Reducing the Cost of GPU Cold Starts in Serverless Deep Learning Inference Serving

- Venue and year: STARLESS workshop at IEEE PerCom Workshops, March 2023 (pages 225 to 230 in the proceedings, DOI 10.1109/PerComWorkshops56833.2023.10150381)
- Authors: Justin San Juan and Bernard Wong, both University of Waterloo (from the PDF header). Wong is the second and senior author.
- Open-access PDF: https://cs.uwaterloo.ca/~bernard/starless-coldstart.pdf (6 pages)
- Code: none found. The paper gives no code link and a web search for a repository returned only the PDF and index pages.
- Data: one hour of the Internet Archive "ArchiveTeam JSON Download of Twitter Stream 2018-04" (https://archive.org/details/archiveteam-twitter-stream-2018-04). The item metadata states no license. The paper does not say which day or hour it used. Simulator parameters come from the authors' testbed (Fig. 1, Fig. 2, Fig. 7).
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: fail (no released simulator; the autoscaler and the baseline's start state are only described in prose)
  - data: partial (public, but no license, and the hour used is unknown)
  - compute fit: would pass (a discrete-time simulation)
  - scale: would pass
- Result: fails the gate on the artifact. Not scored further.

## Candidate 2: Domino: Using Network Measurements to Reduce State Machine Replication Latency in WANs

- Venue and year: ACM CoNEXT 2020, Barcelona, pages 351 to 363, DOI 10.1145/3386367.3431291
- Authors: Xinan Yan, Linguan Yang and Bernard Wong, all University of Waterloo (from the PDF header). Wong is the last and senior author.
- Open-access PDF: https://cs.uwaterloo.ca/~bernard/2020-domino-conext.pdf (13 pages)
- Code: https://github.com/xnyan/domino at commit 24eec3bed5b9a0354c1863b64b3a6e2ddc1dadba, Apache License 2.0 (LICENSE file read). The protocol is Go. The trace analysis behind Section 3 Fig. 3 and Section 5.4 Tables 2 and 3 is plain Python (trace/azure/fig/owd.py, common.py, gen-arrivaltime*.py) using only the standard library and numpy. It is written for Python 2 (print statements, `long`), so it needs a small Python 3 port or a separate reimplementation.
- Data: the authors' released Azure inter-region probe trace, 6 datacenters, 24 hours, one probe every 10 ms per ordered pair: https://rgw.cs.uwaterloo.ca/BERNARD-domino/trace-azure-globe-6dc-24h-202005170045-202005180045.tar.gz (4,612,923,788 bytes; HTTP 200 on 2026-12-02). The tarball already holds parsed text files (`<src>-<dst>.log.txt`, columns SendTime RevTime ServerClockTime in ns), so the Go parser is not needed. No data license is stated beside the trace; the repo README names it as part of the release. Use: local analysis only, raw trace kept in the shared cache, not redistributed.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: pass (Apache-2.0 Python scripts for the exact analysis)
  - data: pass (public, released by the authors; license not stated, recorded above)
  - compute fit: pass. Each pair is about 8.6 million probes over 24 hours. The released loop sorts a window of about 100 values per probe, so one pair at one setting is minutes in pure Python, and a one-hour slice is seconds. Rough estimate, not measured.
  - scale: pass. The effect is a per-pair rate and a P99 misprediction, and both should still show on a one-hour slice of a few pairs. The full 30 ordered pairs at 24 hours can run later as a heavy job.
  - no live measurement, no timing study, no compile step.
- Result to reproduce: arrival-time prediction using the 95th percentile of one-way offsets in the last 1 s window.
  - Table 3: P99 misprediction up to 6.24 ms with Domino's timestamp-offset method.
  - Table 2: the half-RTT method on the same trace, more than 2 s for one pair.
  - Section 3 and Fig. 3: correct prediction rate of 93.86% to 94.86% across pairs.
  - Section 4: from the Table 1 RTTs, Fast Paxos beats Mencius in 32.5% and Multi-Paxos in 70.8% of placements.
- Substance scores:
  - scientific value: 21/30. The claim that recent probes predict arrival time is the premise of the whole protocol.
  - centrality: 20/25. Fig. 3 and Tables 2 and 3 justify DFP's timestamps.
  - headroom: 14/20. Open questions include the window and percentile trade-off across all pairs, behaviour during the NSW route change visible in Fig. 1c, and a skew-aware half-RTT control.
  - scale invariance: 12/15. Per-probe statistics, though a 1-hour slice can miss rare events.
  - application and fit: 8/10. Distributed systems and WAN measurement, his stated area.
  - total: 75/100.

## Chosen paper

Chosen paper: Domino (CoNEXT 2020), candidate 2. It is the first of the 2 shortlisted candidates to pass the gate:
- released Apache-2.0 Python analysis code
- a public trace released by the authors
- a count and tail-misprediction result that runs on a CPU in minutes

Candidate 1 failed because no simulator was released.
