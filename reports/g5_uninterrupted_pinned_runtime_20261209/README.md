# Uninterrupted pinned archive replay — 9 December 2026

Base main: d8139795d97ddb674854cc9aa6a307aac541f00f (PR #71, successful CI run 48208022026). Executed using all five original ZIPs, five source-only CI kits from that run, and the exact merged Charging A verifier. Python 3.13.5, Linux, up to three source processes and four Charging workers, one numerical-library thread per child. Verified the new orchestrator Git blob against the executed local script: 1ff4b2e39b1a1ebabca6467c023f24947dfc6ad4.

The new command completed all stages in one invocation, no checkpoint reuse, retry, or interrupted stage. Published workflows.json only after checking all output hashes and rehashing the five original archives. The local full receipt SHA-256 was b87f02f9b94b31dc441a2148180856d970af414132144a2380022640c2b2ecaf. The following records describe that run; the full receipt also enumerates all 18 individual source hashes and counts.

| Stage | Verified result | Wall seconds |
|---|---|---:|
| Source adapters | 18/18 historical stream hashes, 10,957 records (10,729 available; 228 unavailable; 80 reviews; 4 notifications) | 33.8353 |
| NASA SOH | 1,784 source forecasts; 7,136 adaptation rows; both historical CSV digests | 0.2348 |
| Charging A | 238 trials; 404,488 normalized outputs | 28.7893 |
| Charging B | 92 posts; 155,841 normalized outputs | 30.1173 |
| Entire invocation including integrity checks and publication | 5/5 original archives unchanged; combined Charging SHA-256 matches historical reference | 96.8257 |

Combined Charging digest: 0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b. Charging notifications: 15,020. Source stream references used a local projection from the previous actual receipt; all 18 values compared to the committed clean_checkout_replay.json at the base revision. NASA policy summary SHA-256 67fea4eb57eb4063fe51f01bdefac9c936f9584c46aedc4dc74def8a97d03770; prequential predictions SHA-256 9f6435ee7573ae192aa7392612c5fefca8020516030f972aec4dbf665609634b.

Four actual preflight negative controls (missing ZIP, corrupt Battery ZIP, wrong source reference inventory, existing output directory) were rejected with no success receipt. Four additional local parameterized unit tests passed. Previous source-adapter fault recovery and current-run preflight checks are separate evidence; no new full stage-failure recovery or second uninterrupted replay is claimed.

## Reproduction

From the repository with five original ZIPs available outside it:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/verify_combined_pinned_runtime.py \
  --packages-dir "<original ZIP directory>" \
  --output-dir "<fresh external output directory>" \
  --reference reports/g5_source_scenario_20261204/clean_checkout_replay.json \
  --workers 4
python -m pytest -q tests/test_combined_pinned_runtime.py
```

The actual run used the exact pinned-table Thrift/Snappy decoders rather than PyArrow and the offline checked batch-prediction adapter for Charging A. The elapsed time is offline replay workload timing, not live latency or a valid same-environment speedup benchmark. This is the bounded research scenario, not a fresh run of the original general Parquet-focused verifier's additional candidate evaluations. NASA adapts frozen held-out forecasts rather than refitting. No new physical vehicle validation, model promotion, full G5/G6 flag, or academic grading claim. Hosted CI pending.
