# BDAPP — saved replay load and recovery verification (2026-12-01)

## Engineering changes

- Removed the per-event fingerprint set from saved playback: a repeated event necessarily has the same task/horizon assessment time, and strict increasing order already rejects it. State for order checking now scales with the number of task/horizon keys rather than event count.
- Write the human-readable report before publishing summary.json, using a temporary summary file and same-directory rename as the completion marker. Missing summary or failed status is not a consumable run. This is not a claim of power-loss durability or transactional filesystem writes for the whole output directory.
- Compare recomputed normalized and warning streams in 1 MiB chunks instead of loading both full output files into memory.
- No change to source data, thresholds, models, accepted task contract, original flags or scientific acceptance status.

## Executed tests

Python 3.13.5 on isolated Linux environment. All **36/36 targeted Python tests passed** (0.28 s reported by pytest). Three new tests inject report-write failure, final summary rename failure, and corruption of the final source stream followed by recovery in a fresh output directory. Earlier 33 checks were rerun. The original bundled 15-record dashboard export was regenerated and matched the earlier export byte for byte.

Exact tested Git blobs:
- research_replay.py: 2a9b7a233c002409d2deb6ce3a4525c5b7a9cc62
- replay_dashboard_report.py: e402fb832a56dfbb797c8c849a33fc925c5145fc
- test_replay_robustness.py: b7374af79ab525dc32142371363111d3e8fa45b2
- benchmark_bdapp_load.py: 8d2f796c3a309374ab48d7ce903616b6eb23eb45

## Measured synthetic workload

One synthetic monitoring stream per component; 1,000 and 10,000 records per stream. Fixed deterministic generated flags and valid task-specific clocks. No model inference; values and flags are synthetic engineering inputs, not measured faults, false alarm rates, or independent EV evidence. Each workload ran twice in fresh output directories with equal summaries; the exporter separately recomputed and byte-compared the first run.

| Total records | Replay seconds | Records/s | Verified export seconds | Output bytes |
|---:|---:|---:|---:|---:|
| 5,000 | 0.2631 | 19,003 | 0.2710 | 9,429,617 |
| 50,000 | 2.0912 | 23,910 | 2.2649 | 94,284,387 |

At 50,000 records: 45,000 available, 5,000 unavailable, 10,000 synthetic review flags, 5,000 synthetic notification flags. Counts match the workload definition. No episodes inferred in sparse mode. One observed timing per workload, not a latency SLA or peak-memory measurement.

Developer reproduction: python scripts/benchmark_bdapp_load.py. Targeted test reproduction: PYTHONPATH=src pytest tests/test_warning_replay.py tests/test_warning_pipeline.py tests/test_replay_dashboard_report.py tests/test_replay_robustness.py.

## Recovery boundary and next gates

Recovery means repairing the input or resolving the write failure and running again in a fresh directory. Interrupted artifacts are retained, not resumed or consumed as a complete run. No automatic resume, durable checkpoint, abrupt process kill or real disk-full/power-loss experiment was performed. Earlier 91 dashboard logic checks remain historical; UI code was not changed or rerun in this increment.

Full original-archive G5 reattestation, source-input-to-model inference, real browser acceptance, source-specific warning timing and independent EV validation remain OPEN. The branch remains a research prototype; no hosted CI or repository-wide PASS claimed.
