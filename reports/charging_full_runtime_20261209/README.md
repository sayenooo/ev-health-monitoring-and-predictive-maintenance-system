# Full Charging A/B runtime — 9 December 2026

PR #70 passed research CI 48069128704 and merged at 80ecd808898445dc3b23742f1d3baf689dc21573. Recovered original ZIP and source-only CI artifact 16171722591. Actual local executions used Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, sklearn 1.8.0, four workers and one numerical-library thread per worker.

Verified all 19 pinned source artifacts before loading the frozen bundles. The first single-row inference attempt exceeded the 200-second environment execution limit; confirmed completion of the first 80 trials. No success receipt was published. A new offline verifier batches the frozen 100-tree forest predictions for one trial, using strictly causal StreamFeatures inputs. Each actual ChargingCurrentRuntime.step() still updates features, pending estimate, episode and decisions sequentially and consumes a cached row prediction ONLY if its complete feature vector matches exactly in order. Persistence paths unchanged. No change to deployed runtime or model/threshold. All 53,303 batched forest predictions consumed. Output of 104 trials from the interrupted attempt matches the optimized output byte-for-byte, including 26 forest trials; four differing/incomplete files excluded, 130 absent.

| Gate | Result |
|---|---:|
| Controlled trials | 238 |
| Runtime input snapshots (supported subset of 237,582 grid rows) | 202,244 |
| Monitoring available / unavailable | 200,727 / 1,517 |
| Expectation available / unavailable | 200,966 / 1,278 |
| Available reference matches | 401,693 |
| Max numeric prediction delta | 0 A |
| Monitoring notifications | 235 |
| Runtime A total | 404,488 |
| Runtime A elapsed seconds | 26.0774 |
| Runtime B posts / history rows | 92 / 441,072 |
| Runtime B results / notifications | 155,841 / 14,785 |
| Runtime B single vs batch checks | 276 |
| Max B probability delta | 0 |
| Runtime B elapsed seconds | 27.3815 |

Reexecuted actual pinned B runtime in a fresh directory. Rehashed every newly produced per-trial and per-post result file and compared against its receipt. Concatenated bytes in original sorted trial order, monitoring then expectation per snapshot, followed by sorted post order. Total 560,329 normalized records, 15,020 original notifications. SHA-256 exactly matches the earlier complete Charging runtime reference: 0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b. These are separate sequential runs and post-run aggregation, not one uninterrupted multi-component workflow. No inference latency, prospective independent field acceptance or physical failure probability claim.

Three new unit tests passed locally, checking incorrect feature order, consumption exhaustion, nonfinite outputs and empty batch. Uploaded verifier Git blob e28d619a02859dd79f1b9620ac36d7b8e27ff84a matches executed script. Hosted CI pending. PyArrow remains unavailable; exact pinned table decoders use Thrift/Snappy. Original focused verifier's other candidate metrics were not repeated. No global flags changed.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/verify_pinned_current_runtime.py "<original Charging ZIP>" --output-dir "<fresh A output>" --workers 4
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/verify_pinned_session_runtime.py "<original Charging ZIP>" --output-dir "<fresh B output>" --workers 4
python -m pytest -q tests/test_pinned_current_runtime.py
```
See acceptance.json for actual combined hash. Next gate: uninterrupted current-revision source + NASA + full Charging orchestration and failure recovery, not new retrospective model selection.
