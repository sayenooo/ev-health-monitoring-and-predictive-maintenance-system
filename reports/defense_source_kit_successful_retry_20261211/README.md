# Successful defense source-kit retry — 11 December 2026

**PASS_SCOPED; actual uninterrupted runner, exit 0.** This is a new run after the [interrupted attempt](../defense_source_kit_interrupted_20261211.md), not a replacement of its historical status.

- Source-kit revision: b4d79ec9be50c1897b9f54928f2a5729f6e44df7, six artifact ZIPs from successful run 48790600472 (all SHA-256 and CRC passed; 109 unique extracted files independently byte-checked against the artifacts). See [earlier kit inventory](../defense_source_kit_replay_20261211/README.md).
- Compared full Git trees at that revision and 86f76906a7e034f68552778bd7034843f3bc384e: 791/791 previous blobs in components/, src/, scripts/, tests/ identical; two standalone added external-source audits. This is NOT a fresh checkout of main.
- All five private ZIPs independently SHA-256/CRC checked: 411 entries, 376932789 bytes. Registry hashes unchanged. No raw data or per-event outputs published.
- Python 3.13.5; PYTHONPATH=src, four workers, single-thread BLAS/OMP/MKL/NUMEXPR. The run used a new output directory and unmodified source-kit runner. Direct Git clone unavailable in this environment. No new clean dependency installation or Windows attestation.

| Result | Observed |
|---|---|
| Outer elapsed (/usr/bin/time real) | 103.42 s |
| Computational workflow monotonic | 98.47209181000017 s |
| Source streams | 18/18 |
| Source results | 10957 total; 10729 available, 228 unavailable, 80 reviews, 4 original notifications |
| NASA | 1784 forecasts, 7136 policy rows; both reference hashes matched |
| Charging A/B | 404488 / 155841 records; total 560329, historical combined hash matched |
| Journals | 22/22, totals reconciled |
| Runner exit code | 0 |

All three parent-receipt SHA-256 digests were independently recalculated from actual files and matched the final aggregate. The bridge's parent-workflow digest also matched. Exact final JSON SHA-256: 8f5b21ccf9f92f613e946eb9f609774e0b3c11de1eaea563d249c26ae0b78709. Run stdout/timing SHA-256: ad97e70d7d42430d96a6b48bd426edac6a75fa059a3ee090756eac8106b349af. [Aggregate final receipt](final_summary.json) retains only the recorded result and hash chain. Intermediate source-bearing files are not published.

Timing is not a controlled speed comparison or live response latency. Earlier clean-checkout 92.58 s and slide snapshot 164.24 s remain separate historical records. Full G5/G6, independent EV validation, Windows and _009 acceptance remain false/open. No model changes or deployment changes.
