# F07 — continuous final original-archive runner: PASS

10 December 2026, Linux Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, four workers and one numerical-library thread. The original five ZIPs remained local. Final orchestration source-only artifact 16405456623 (CI run 48543865448; PR #94, head fe55968f8794bb10378fe23012a01a677eaeadd9), SHA-256 5f4cf68288df3ea0e93d12f1ffb07818cbc21083cf717dbeb710ae5b5856dbd2, was extracted into the existing source-only kit. All nine selected orchestration and registry Git blobs matched the committed main revision 680d24891014139698388a3a3e991727ada24179; no source edits were made for this invocation. This is an actual uninterrupted invocation of the committed CLI, not a receipt fabricated from prior separate runs.

```bash
PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python scripts/run_healthcar_final.py --packages-dir /path/to/original-zips --output-dir /path/to/fresh-run --workers 4
```

Process exited **0** and published the final receipt. All five ZIP hashes and 18/18 source output hashes matched; both NASA CSVs and the combined Charging A/B historical digest matched. The byte-preserving bridge and committed unified audit passed. SQLite integrity, input multiset reconciliation, latest retry and rollback checks completed for all 22 histories.

| Stage | Result | Recorded seconds |
|---|---|---:|
| Source adapters | 18 streams; 10,957 results; 228 unavailable; 80 reviews; 4 original notifications | 34.669983 |
| NASA policy replay | 1,784 saved forecasts; 7,136 policy rows; 2/2 output hashes | 0.240192 |
| Charging A | 404,488 outputs; 238 trials | 34.371049 |
| Charging B | 155,841 outputs; 92 post IDs | 32.403325 |
| Combined archived workload | All historical output hashes; 560,329 Charging A/B results | 105.827745 |
| Derived source bridge and journal audit | 22/22 histories, 22/22 rollbacks, source inputs reconciled | approx. 4.10 (file timestamps, not instrumented stage) |
| Full run | Final receipt published, exit 0 | approx. 109.93 (directory creation to receipt timestamp) |

The combined Charging runtime SHA-256 remains `0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b` with 15,020 original notifications. No unified vehicle score or new physical-failure probability was produced.

## Final receipt chain

[Exact final summary](final_summary.json) (SHA-256 `65a39e5935885d5e5e2185c8791d28d3e1d20d7a2a43953076c255ab6fc96543`).

| Actual output | Independently rehashed SHA-256 |
|---|---|
| workflow/workflows.json | `a9c01dbc96f95dd6a47acdc000f7819057aaa6567498fa56320a5c94fce81fd5` |
| source_bridge/summary.json | `15f870d1990a32899db0c04a171ccc74ba87c5c01c74912c5186905fadf77b8a` |
| journals/summary.json | `4c5ff4711ac8db8d74e485a0c328ea2148e375aa382a7d83f47b14ab19e72190` |

The journal receipt is suitable for local dashboard import. A local evidence ZIP containing the exact seven aggregate JSON receipts and execution log was produced separately (SHA-256 `b57243eb0b9292f32cedf240b62658c525635f1c8bbecd265e891163814ea23d`). No original data, raw JSONL streams, model binaries or SQLite databases are committed by this evidence increment.

## Remaining scope

The previous open *continuous F07 execution* item is satisfied for this pinned Linux offline research scenario. It does not establish independent physical EV validation, calibrated field warning performance, live operation, exhaustive stage-by-stage interruption recovery or in-place resume, or the remaining original scientific plan gates. Full G5/G6 and independent validation flags remain false. Historical 9 December 96.83-second run excluded journal stages; these timings are not a controlled performance comparison.


## 10 December — controlled interruption and recovery

The actual F07 process group was interrupted with SIGKILL during source replay after the first verified stream (exit -9). No final or workflow receipt was published, no non-zombie process in the group remained, and reusing the incomplete directory was rejected (exit 1). A fresh invocation of the unchanged CLI on the original five ZIPs completed in 105.18 seconds (exit 0), with identical source/companion evidence and 22/22 matching per-journal digests. [Recovery evidence](../f07_interruption_recovery_20261210/README.md). PASS_SCOPED for this early-interruption and fresh-restart scenario; not an in-place resume, exhaustive stage-failure test, or power-loss test. Full scientific G5/G6 and independent field EV validation remain false.
