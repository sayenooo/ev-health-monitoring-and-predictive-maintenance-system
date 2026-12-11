# P1.2 — post-UTC-fix original-archive replay, 11 December 2026

PASS_SCOPED. Executed one uninterrupted original run_final_revision_attested.py invocation at exact commit 8fb6d4abe2691c684e98855753f74195445cc966, tree bc7fbbdbab6f2788ae204aee512b882586e2399a. Exit code 0; wrapper elapsed 164.23617077899962 s, computational workflow 156.74714491000032 s. Four workers, no split outputs reused. Original five archive SHA-256 values matched registry before and after. Clean shallow Git object database recovered via [export run 48765115763](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48765115763), artifact 16513535477. ZIP digest independently verified 4becebcc37c4b94cf3659d3dd8d87cca7db9bb41574fb2129899efbc59b1fd46; inner tar 2a1f918703f2ebf1a3222d5d722e0e4c4ddeaceb3add696eec3dfdf9ef331735. Git fsck connectivity and clean checkout before/after passed.

| Stage | Result | Seconds |
|---|---|---:|
| Source | 18/18 exact hashes, 10957 records, 10729 available, 228 unavailable, 80 reviews, 4 notifications | 51.785025 |
| NASA | 1784 forecasts, 7136 policy rows, 2/2 hashes matched | 0.339059 |
| Charging A | 238 trials, 404488 records, max prediction delta 0 | 51.316096 |
| Charging B | 92 posts, 155841 records, 441072 history rows, 276 single matches, max probability delta 0 | 48.002997 |
| Combined Charging | 560329 records, 15020 notifications, historical digest matched | |
| Journals | 22/22, independently reopened read-only, SQLite integrity and canonical output event hashes matched | |

Combined Charging SHA-256 0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b. Charging A digest b38f523ab159f081fc266fbc54ab83b62c72acfbc431a2d358aad3fbe03d08ba, B digest 171c77190ea82b93a5d2e49e28190b39a8d99ea5da132c7de9b520b271f9fcc1.

## Independently verified local evidence hashes

| File | SHA-256 |
|---|---|
| revision_attestation.json | 72f6161a47fcdb80f7137190893388981a876435f49596d4d71cbf872841f23e |
| summary.json | 5a33a5d2b35b61a571818c168f60b8f7912f397145c3208214783fa858b9e703 |
| workflow/workflows.json | 72a6cdbad7c96829d034b76c964bc3e8fd7cd1ae0ec00c077b548b8286f54c2a |
| source_bridge/summary.json | 5c70dbb54ba1e9d4357362f440ad1157096743baa7dece2d5699fdfaaf01f073 |
| journals/summary.json | 93fc279edbc989e16926343bdcf558d86315f31297a1d154c536a1dd22b65f4a |
| workflow/charging_a/acceptance.json | f5381c37a44e1e79cc609ac3af5c3b6ec3d0724730d01f38d002a487aa637dc4 |
| workflow/charging_b/acceptance.json | 3a0ad982f5447e257686c86a9016193bedebaeb0bd368dd8f9abdb785a74204f |
| execution.log | e41908827963399ab5b058e83e1debe4fef44ab693a86955b559b7184ef32ab9 |

Local evidence ZIP SHA-256 f9e24befa6bf40968150408ae0d0f3b26cb3cf7c0255e5833d1b19b1e9728111, 39389 bytes, CRC pass, delivered separately. No private raw inputs or individual prediction rows uploaded. Linux Python 3.13.5, numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3, pyarrow absent, Thrift 0.20.0; observed environment, not fresh pinned dependency installation. Time is offline replay, not live performance.

Later main fcb12cca063d1a7bd81e04e2e21194aa400f880a comparison showed 78 changed paths, 19 added separate audit/probe scripts, remaining changes workflows/docs/reports/README, no existing executable replay files modified. Later main Research CI 48765233628 and P1.5 CI 48765190502 succeeded. Exact attestation is only for 8fb6d4a, not a new invocation on fcb12cc. Full G5/G6 and independent EV validation remain false. No new scientific acceptance.
