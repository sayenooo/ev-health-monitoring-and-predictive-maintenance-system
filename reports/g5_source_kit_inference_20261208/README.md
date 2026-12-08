# G5/G6 — 18-source inference rerun, 8 December 2026

## Executed acceptance

Downloaded five source-only artifacts from research CI run 47995206357: BMW 16138597189, Motor 16138158375, Inverter 16138728224, Thermal 16138113635, Charging 16139321120. Merged the source kits locally and ran their actual preparation and inference CLIs on the original archive files, with Python 3.13.5 on Linux, three parallel workers, one numerical-library thread per process. The source-only kit revision predates the PR #65 retained-export verifier merge; that merge adds verifier/test/report files, not inference code.

The first eight BMW inference attempts correctly failed because the source-only kit did not contain the pinned electrical Ridge coefficient evidence file. Restored that exact repository file and independently verified SHA-256 6a3016bd324d38681d99fb69709836741387b2b9f0b0793953a5e5c392dd15b2. Reused the original prepared inputs, executed all eight successfully. This PR adds the missing file to the BMW source-only CI artifact path list; the newly packaged artifact itself has not yet been tested.

| Component | Streams | Results |
|---|---:|---:|
| BMW voltage | 8 | 555 |
| PRONOSTIA persistence + Paderborn classifier | 7 | 7552 |
| IGBT | 1 | 196 |
| Thermal | 1 | 1624 |
| Charging current | 1 | 1030 |
| Total | 18 | 10957 |

All 18 output SHA-256 values matched reports/g5_source_scenario_20261204/clean_checkout_replay.json. Counts independently recomputed from actual output JSONL: 10729 available, 228 unavailable, 80 reviews, 4 research notifications, no physical failure probability. BMW raw measurement window provenance verification enabled; PRONOSTIA, Paderborn, IGBT use verified retained feature tables; Thermal and Charging use original pinned grids, with the specialized decoders because PyArrow is absent. Not a full raw sensor re-extraction or live deployment.

Timings are individual batches, not a clean single end-to-end latency measurement: failed BMW preparation+inference batch 11.9251 s, remaining 10 preparations+inference 21.8471 s, BMW inference-only retry 6.3664 s.

## Actual input corruption/recovery

Appended a newline to a copy of TripA01 completed_windows.csv, retained original manifest. Actual inference CLI rejected the altered input with exit 2: "new input CSV changed since declared SHA-256". No output directory was created. Reran with untouched original input; recovered output bytes matched the successful TripA01 run and its published hash 185c618c01c663634d5cb3e7704dea2c61d85ec96ad773252d35d8615e767b07. Original source bytes remained unchanged.

PR #65 CI run 47997835722 passed and merged at 50346b7a5aef33fe14113177f93851fb24ece2d5. This new PR fixes source kit packaging, not a model or threshold. NASA SOH and full Charging B companions were not rerun in this increment; the full combined workflow and current-revision global failure recovery remain outstanding. No change to global acceptance flags or independent EV validation.
