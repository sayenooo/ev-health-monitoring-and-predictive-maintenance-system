# P0.4 — physical-object independence and feature provenance

11 December 2026. Initial crosswalk and first new executable audit. No model promotion or global scientific acceptance. Distinguish declared split IDs, verified retained row membership, actual fitted-model training provenance, and external physical identity. An ID-disjoint split is not sufficient for independent field validation.

| Study | Unit / input origin | Existing evidence | Remaining evidence |
|---|---|---|---|
| Battery A | BMW trip snapshots and NC2023 vehicle-grouped development profiles, separate sources | Eight BMW trip replays; NC2023 347 exposed EVs; external EVBattery overlap screen | BMW trip identity is not independent VIN; independent confirmed fault cohort and physical identity mapping |
| Battery B | NASA discharge capacity, CALCE laboratory series, separate INL reference capacities | 636 NASA MAT capacities; 5662 CALCE historical values, 6 retained timelines; four INL VINs; causal tuning boundary purge documented in F01 | Publisher archive confirmation, exact fitted membership and prospective EV capacity validation |
| Motor A | Paderborn completed four-second signal records and nominal regime context | Raw parity 952 records, exact cross-bearing fingerprint screening | New retained membership check; context is nominal, not independent traction-motor calibration |
| Motor B | PRONOSTIA completed vibration snapshots and trailing history, target +300 s | 7532 source records, raw mirror parity and prior causal checks | New exhaustive retained feature and split check; source units and independent traction-motor identity |
| Inverter A/B | Four laboratory IGBT devices, capture features and causal lag history | Exact modeling cohort and task-card hashes, source preparation audit | Independently reconcile each role against heldout output and capture-time feature availability; not whole EV inverter |
| Thermal A/B | Four CUPRA Born, causal 10-second grid and future temperature | 12979804 raw rows, exact grid hash, 36 causal/identity checks | Per-fold membership reconciliation, cross-vehicle identity provenance and new EV families |
| Charging A | Controlled response recordings, completed source samples | Three pinned OSF sources, 237582 independently aligned snapshots, 36 core-duplicate files | Physical EV/EVSE identities, source interpolation and shared-trial grouping |
| Charging B | Session-start context and previously completed-session history | 441072 eligible sessions, 10/10 independently reconstructed history fields; all 92 test stations seen in training | Actual report latency, physical EV/EVSE identity, independent network, true prefix telemetry |

## New execution

[Motor audit](../scripts/audit_motor_split_feature_provenance.py) independently checks five frozen table hashes, full disjoint fit/tuning/calibration/test bearing memberships per fold, exact heldout keys/labels and all retained B causal feature and target values using vectorized trailing history. It does not load fitted model artifacts or prove actual training membership. [Run 48723486195](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48723486195) queued at inspection; no PASS claimed yet.

Existing source receipts: [matrix](BDAPP_PRIMARY_SOURCE_AUDIT_MATRIX_20261211.md), [capability registry](../plans/capability_registry.csv), [F01/F02](BDAPP_F01_F02_ML_ACCEPTANCE_20261210.md). This crosswalk describes existing evidence and gaps rather than new tests for every study. P0.4 remains PARTIAL.
