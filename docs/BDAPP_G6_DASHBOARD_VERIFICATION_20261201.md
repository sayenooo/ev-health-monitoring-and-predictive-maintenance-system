# BDAPP G6 — Dashboard verification, 1 December 2026

**Bounded result: 44/44 dashboard checks passed. Full G5/G6 remains OPEN.**

The exact saved GitHub dashboard and test module were fetched and executed using an isolated JavaScript runtime with a simulated DOM. This checks actual interface logic, not Chromium/Firefox rendering, accessibility-tree conformance, actual file picker behavior, model execution or physical EV science. No user files were loaded.

- Dashboard Git blob: `05a1b37da02d2946d5a874346fba966671962b1d`
- Test module Git blob: `92f41822921f65733ffbb54b08653b672e7bf148`
- Source evidence ledger Git blob: `5be9b121f2de4c73b2d6429472c143092849cb9f`

## Results

| Check | Result |
|---|---|
| Exact ten A/B rows match closure ledger | PASS |
| Initial ten cards | PASS |
| Battery filter | PASS |
| Battery Monitoring | PASS |
| Battery Prediction | PASS |
| Motor filter | PASS |
| Motor Monitoring | PASS |
| Motor Prediction | PASS |
| Inverter filter | PASS |
| Inverter Monitoring | PASS |
| Inverter Prediction | PASS |
| Thermal filter | PASS |
| Thermal Monitoring | PASS |
| Thermal Prediction | PASS |
| Charging filter | PASS |
| Charging Monitoring | PASS |
| Charging Prediction | PASS |
| Reset filters | PASS |
| Valid structure | PASS |
| Reject failed status | PASS |
| Reject wrong schema | PASS |
| Reject wrong mode | PASS |
| Reject blocked | PASS |
| Reject malformed blocked flag | PASS |
| Reject unbound | PASS |
| Reject full integration inflation | PASS |
| Reject G5/G6 inflation | PASS |
| Reject external EV inflation | PASS |
| Reject physical failure inflation | PASS |
| Reject missing component | PASS |
| Reject duplicate component | PASS |
| Reject aggregate mismatch | PASS |
| Reject negative count | PASS |
| Reject fractional count | PASS |
| Reject missing count | PASS |
| Reject notifications on unavailable | PASS |
| Reject bad hash | PASS |
| Local file renders five rows | PASS |
| Invalid JSON clears stale data | PASS |
| Oversized file rejected before read | PASS |
| Read error remains unavailable | PASS |
| Clear selection | PASS |
| New selection wins over delayed valid file | PASS |
| New selection wins over delayed read failure | PASS |

The inventory validator rejects non-research mode, failed/blocked status, inflated acceptance flags, missing/duplicate components, invalid counts, and inconsistent aggregates. It validates hash format only, not the bytes of referenced JSONL streams. Stale asynchronous reads cannot replace a newer selection. Keyboard focus is restored to the selected filter after the controls are rerendered.

Reproduction for developers: `node demo/bdapp/run_checks.mjs` (Node.js, no npm dependencies). The command is provided for reproducibility, not a requirement for the user.

## Remaining gates

- Real browser/device rendering and keyboard interaction acceptance; actual saved inventory display.
- Independent reattestation of both original G5 output trees with the canonical verifier.
- Complete integrated source-input, missing/invalid input, duplicates/out-of-order, recovery, warning policy, workload and latency evidence.
- Independent physical-EV validation, including source-specific scientific gaps.

The local 899-test result and two-run match are historical evidence, not results of this dashboard test. No model or threshold changes. No claim of hosted CI pass.
