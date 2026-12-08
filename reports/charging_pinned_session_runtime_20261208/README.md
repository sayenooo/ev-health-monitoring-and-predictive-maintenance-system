# Charging B — full session runtime without PyArrow

8 December 2026. Base main 24a5c41705c08f613ff651a2a3d2136498fc7a79, after PR #69 merged. Executed on the retained original archive with the exact source-only runtime kit, Python 3.13.5, four worker processes and one numerical-library thread per worker.

## Actual execution

Extended the existing bounded, SHA-pinned Charging grid decoder to read the single approved session feature table, not arbitrary Parquet. The original archive SHA-256 and all 19 source-bound files were verified before loading the frozen model. The feature table contains 441,072 rows and 29 columns. Independently reconstructed historical features from the original transaction CSV and compared all history columns at absolute tolerance 1e-12 (history time exact). Invoked the original ChargingSessionRiskRuntime on every post; completions were ingested with reported_at=end, as in the original retrospective protocol. The frozen month encoding is derived from training rows only. No model fit or threshold change.

| Gate | Observed result |
|---|---:|
| Source artifacts verified | 19/19 |
| Raw transaction rows | 441,077 |
| Valid history rows | 441,072 |
| Reported post IDs | 92 |
| Test runtime results | 155,841 |
| Original notifications | 14,785 |
| Single-call comparisons | 276 |
| Maximum absolute probability delta vs archived reference | 0 |
| Elapsed seconds | 29.12968354100002 |

All normalized result fields matched the archived reference under the original 1e-9 numeric tolerance and exact structural/text/decision comparison. Probabilities were exactly equal. Canonical per-post output concatenation SHA-256: `171c77190ea82b93a5d2e49e28190b39a8d99ea5da132c7de9b520b271f9fcc1`. This is a session-only digest, not the earlier combined Charging runtime digest.

The same updated decoder also read all 237,582 rows of the original 17-column current grid. The full Charging A runtime has NOT been executed in this increment. The original full focused verifier and complete 560,329-record Charging runtime, including the other candidate metrics, have not yet been rerun on this revision. This alternative uses the fixed source bytes with Thrift and the host Snappy library because PyArrow is unavailable; it is not a general reader. The first execution stopped at a mistyped archive digest in the new verifier; corrected to match the source registry and reran in a fresh directory. No source file was modified.

Three local unit tests passed: reject unapproved table bytes, RLE count limit, and numeric/semantic comparison failures. Implementation file Git blobs read back matched the executed local bytes. Hosted CI pending.

## Reproduce

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/verify_pinned_session_runtime.py "<original Charging ZIP>" --output-dir "<fresh output directory>" --workers 4
python -m pytest -q tests/test_pinned_session_runtime.py
```

Requires Python, project scientific dependencies, Thrift and libsnappy.so.1 on Linux. Output is source-separated per-post JSONL plus acceptance.json after every post passes. The project continues to distinguish session termination risk from physical failure probability. No independent EV validation, model promotion, full G5/G6 flag or uninterrupted combined-workflow claim.
