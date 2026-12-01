# BDAPP Python-to-dashboard report and bounded performance — 2026-12-01

## Verification

The export utility recomputes the sparse replay from the manifest in a temporary directory, compares the completed summary and all normalized and warning JSONL bytes, then writes a new source-separated report. Missing or altered files, incomplete status, unsupported mode and output overwrite fail closed. It does not attest arbitrary external data or full G5 model outputs. Original data and models are unchanged.

- Python tests: **33 passed**, including 8 new export checks, on Python 3.13.5 (0.21 s pytest-reported duration).
- Tested exporter blob: `a4c7da66864df875d37b05ea19f2ff0efb00a3a3`; export test blob: `4474ad8202d84d2d3b7df6c71c7c71127b865726`. Both match the committed files.
- Generated report blob: `17c9f33c038f1fe04ea803fe2239e6533e08ad43`, identical to the local Python export.
- Dashboard blob: `25ea8bb0eccd575e81ad5f6e508fb498f8f571e6`; dashboard test blob: `946b4161f58e8669fa3e2fb8107493825e24607b`.
- **91/91 dashboard simulated-DOM logic checks passed**, including 14 new report tests. No real browser rendering or hosted CI pass claimed.

The bundled report contains 10 source streams, 15 records, 11 available, four unavailable, two review flags and zero notifications, with no inferred episodes. The report is embedded into the offline HTML; tests compare it against the exported JSON. Optional local imports are structurally checked only, not independently attested by the browser. Invalid imports clear old counts, and reset invalidates pending reads.

## Bounded offline benchmark

Actually measured in the isolated Linux x86_64 environment, Python 3.13.5, 5 logical CPUs visible. Used original versioned archived examples (15 records, 10 streams), fresh temporary output locations, monotonic perf_counter, 21 iterations per mode (first discarded). Timings include local saved-result parsing, validation, output file writes and, for export, recomputation plus byte comparison.

| Mode | Median ms | Min ms | Max ms | Measured repetitions |
|---|---:|---:|---:|---:|
| Plain replay | 3.757 | 3.415 | 4.255 | 20 |
| Sparse warnings replay | 4.629 | 4.270 | 6.856 | 20 |
| Verified report export | 4.957 | 4.453 | 7.115 | 20 |

The benchmark script reproduces the measurement protocol, not the exact observed timings. These are **small saved-result workloads**, not per-sensor live latency, full G5 archive throughput, peak RAM, inference latency or physical validation. No extrapolation to a million records is warranted.

## Remaining

Source-input-to-frozen-model integration, full G5 original archive reattestation, large-workload and recovery tests, browser acceptance, scientific duration/hysteresis calibration, and independent EV validation remain open. Draft branch only; no full G5/G6 acceptance claim.
