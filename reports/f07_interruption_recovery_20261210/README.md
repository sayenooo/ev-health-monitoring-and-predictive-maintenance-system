# F07 — controlled whole-runner interruption and fresh restart

10 December 2026. Actual local Linux execution of the same committed F07 CLI and source-only kit as the [continuous run](../f07_continuous_final_run_20261210/README.md), with five original SHA-verified ZIPs, Python 3.13.5, NumPy 2.3.5, pandas 2.2.3 and scikit-learn 1.8.0. No production source code was edited. An external local harness launched the CLI in a new process group, waited for the first verified source output (TripA03, 67 records), sent SIGKILL to the group, then inspected the output directory and Linux process table.

| Check | Actual result |
|---|---|
| Interruption after first verified source | Exit -9 (SIGKILL), 6.035909 s |
| Remaining non-zombie processes in process group | 0 |
| Final receipt / partial final receipt / workflow receipt | All absent |
| Attempt to reuse interrupted directory | Rejected, exit 1 |
| Fresh directory, same command and original ZIPs | Exit 0; 105.175596 s elapsed |
| Archived computational workflow | 100.248800 s |
| Source / NASA / Charging output evidence | Exact equality to prior successful run |
| Journal inventory and per-journal digests | 22/22 match prior successful run |
| Five original archive SHA-256 before and after | 5/5 unchanged |

The fresh invocation rechecked 18 source streams, 10,957 source records (228 unavailable, 80 original review flags, 4 original notifications), 7,136 NASA policy rows and 560,329 Charging A/B results. It re-ran the unified journal audit, including its transactional rollback and latest-row retry checks. All three final child receipt digests were independently recomputed and matched the fresh final summary.

[Actual aggregate receipt](recovery_receipt.json) (local SHA-256 `ec5e1a0290b753f7cc02362dfb5c2b9d114586b58bf7ba57a98f71e805b66f65`). The local evidence ZIP additionally contains the exact successful receipts, logs and test harness. The evidence excludes original datasets, model binaries and SQLite contents.

## Acceptance boundary

**PASS_SCOPED** for early real process-group interruption during source replay, refusal of the incomplete output directory, and full clean restart on the pinned Linux offline scenario. This is not an in-place resume, checkpoint continuation, power-loss test, automatic process-tree cleanup by the CLI, or exhaustive interruption at every stage. Full G5/G6 scientific acceptance and independent physical EV validation remain false. The successful-run aggregate receipt hashes may differ between invocations because timing and receipt metadata differ; source/companion content and per-journal digests match. No thresholds, predictions, model choices, or scientific acceptance flags changed.
