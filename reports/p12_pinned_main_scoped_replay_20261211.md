# P1.2 pinned-main source replay — 11 December 2026

**PASS_SCOPED only.** Tested pinned main commit `cb3429bdaa266bbd72d1aca92c86e6bf5dcf71f7`. [Checkout export run 48754272383](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48754272383) succeeded, artifact 16504044726. Local ZIP SHA-256 f80677ae6989fb9d3ba778caee01c0fae90c5502fe4195ea0581b435350d992c and CRC verified. Inner tar.gz SHA-256 e22529ccf23d7d4e8bce16252bcf476ab28aa6946d9a2c7df1547a3a5746b7d9 matched the run log. This is a tracked source export, not a Git working tree: no formal clean-Git revision attestation was run.

All five original Library archives materialized locally; actual SHA-256 matched the pinned registry both before and after the invocation. ZIP CRC passed for all 411 members. Raw inputs remain local; no archive uploaded.

| Component | Bytes | Members |
|---|---:|---:|
| Battery | 7210931 | 75 |
| Motor | 20889153 | 118 |
| Inverter | 3310545 | 55 |
| Thermal | 191321749 | 67 |
| Charging | 154200411 | 96 |

Executed original `scripts/run_healthcar_final.py` with four workers, Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3, Thrift 0.20.0 (below declared requirement; PyArrow not installed). No source edits. The execution environment timed out before the continuous replay completed. The stdout had 16 verified streams; post-run inspection found all 18 child summaries passed and independently recomputed every JSONL SHA-256 against the frozen reference. No matching worker processes remained at inspection.

| Component | Streams | Records | Unavailable | Review flags | Original notifications |
|---|---:|---:|---:|---:|---:|
| Battery | 8 | 555 | 8 | 20 | 4 |
| Motor | 7 | 7552 | 35 | 1 | 0 |
| Inverter | 1 | 196 | 4 | 7 | 0 |
| Thermal | 1 | 1624 | 170 | 44 | 0 |
| Charging | 1 | 1030 | 11 | 8 | 0 |
| Total | 18 | 10957 | 228 | 80 | 4 |

Available 10729, all physical failure probability fields null. Local detailed receipt SHA-256 `736f6920ef25ca4e46f47c8295a8756a5be1f414dbe6a2ecf83643fa9af9a01d`; this Markdown is a summary, not the local JSON. No workflow, bridge, journal, final or revision-attestation receipt present. No new NASA/Charging companion or journal completion established by this invocation. Earlier split receipts on d7b62c8 remain valid scoped historical evidence, not this run. P1.2 remains PARTIAL; no scientific closure. PR #185 diverged from main; separate branch avoids overwriting concurrent main changes. A fresh continuous replay in a sufficiently provisioned clean checkout is still required.

## Subsequent separate-stage replay

Executed locally on the same pinned exported source snapshot, with unchanged original archives. NASA canonical replay 1784 forecasts / 7136 policy rows, both SHA-256 values exact. Original Charging A verifier completed all 238 trials / 404488 records, exact digest and zero max prediction discrepancy (26.989s). Original Charging B verifier completed all 92 posts / 441072 history rows / 155841 records / 14785 notifications / 276 single matches, exact digest and zero max probability discrepancy (28.648s). Independently recomputed every per-trial/post output digest, both ordered aggregate hashes, and combined 560329-record SHA-256 (exact historical match). Unified actual journal audit on byte-preserving copies of the 18 independently verified streams passed 22 journals, 10957 records, 228 unavailable, 80 reviews, 4 notifications; final archive hashes rechecked unchanged. [Aggregate receipt transcribed from actual local execution](p12_cb3429b_split_aggregate_receipt.json); local original JSON SHA-256 `05a323a88d06fed4eaa244d3c655abff96b36df431e6b39da439f6d4113eb939` (GitHub JSON serialization may differ). No continuous final receipt or formal Git revision attestation; P1.2 PARTIAL, no scientific acceptance. No private raw data committed.
