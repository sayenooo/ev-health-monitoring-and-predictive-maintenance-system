# F01/F02 — strict ML acceptance audit and NASA issuance-boundary correction
10 December 2026. Reviewed main 8edcb61cddda2d421864ae8e49296efa9e2d17ca against original Master Plan v2.0 §4, §6–9 and all five subplans §4–9. A completed experiment is not automatically a verified target capability. The earlier research-scope closure describes completed work, not full scientific acceptance.

## F01: acceptance matrix
| Task | Frozen criterion and observed result | Disposition / remaining action |
|---|---|---|
| Battery A | BMW protocol specifies comparison and burden reporting, but no numeric minimum improvement or warning budget. 1.41956 vs electrical Ridge 1.14270 V, 547 windows. NC2023 brand2 primary recall 62.5% <70%. | Retain electrical baseline as separately evaluated runtime; no retroactive threshold. Explicit episode lifecycle, future validation-only protocol and independent compatible EV cohort required. |
| Battery B | NASA selected 0.469/1.259/1.646 pp; drift ties at +1 and wins at +5/+10. Nominal 90%, observed 87.75/80.20/80.21%. CALCE source-fixed coverage 91.08/91.90/91.80%; INL scoped gates passed on four VINs, original eight-VIN target unmet. | Fix inner temporal boundary (below); no model promotion. Audit primary capacity provenance, define model-selection gate and assess independent pack target. |
| Motor A | +0.05 absolute F1 on matching mean-fold metrics: vibration +0.07765, fusion +0.06572, currents −0.06865. Bearing-balanced pooled F1 is a different aggregation. | Fusion-only runtime has lower pooled F1 than vibration; justify integration by sensor contract, not test winner. Regime transfer and complete episode journal remain open. |
| Motor B | 5% MAE gain; candidate 0.04732 vs persistence 0.04069; extra tuning-selected smoothing gains 2.64%, below gate. | Persistence retained; coverage below nominal, field longitudinal target unavailable. |
| Inverter A | 5% gain required; 1.9% observed. 80.9% mean coverage; Device5 7.8 notices/h vs tuning budget 6/h. | Negative comparison retained; inspect baseline selection, context and warning policy; no field diagnosis. |
| Inverter B | 5% gain; persistence selected, ML 0.1401 vs 0.1234 V. | Retain persistence; Vce is not proven aging indicator in this context. |
| Thermal A | 5% gain; 2.1% observed; validation episode budget 2/h met, held-out coverage 89.29%. | Keep historical procedure as evidence; inspect baseline decision without post-test promotion. Missing pump/fan/flow context. |
| Thermal B | Gains 17.2/25.9/34.1%, pass 5% comparison; coverage 89.12/89.34/91.88%. | Temperature forecast verified in source scope; threshold crossing and cooling degradation open. |
| Charging A | 5% gain; 1.54%, below gate. Calibration budget 1/min met. Category holdout selects persistence 39/39. | Preserve original experiment; independent real session profile and source interpolation provenance open. |
| Charging B | Brier 0.08010 vs 0.09096 passes 5%, calibration alert rate 8.80% meets 10%. | Session-start prediction only, not prefix within session as Subplan B1/B3 asks. Missing within-session timestamped telemetry linked to outcomes. Retain frozen start-risk model and separate unimplemented target. |

F01 status: PARTIAL. Ten research experiments exist; the table distinguishes numerical gates, scientific scope and missing work. G2/G4/G6 remain partial for full plan acceptance; G3/G5 PASS_SCOPED. Do not imply negative comparisons require endless retuning. Source: [original threshold trace](../reports/g5_source_scenario_20261204/protocol_threshold_trace.md), component protocols and code. No global flags changed.

## F02: executed NASA correction
The historical cross_cell_soh.partition_fitting_cells splits by target_cycle only. With h>1 some tuning origins precede the last fitting label on the same source cell. This is a violation of the inner issuance boundary; it does not establish leakage of the outer held-out cell. The correction retains target-time separation and additionally requires discharge_index >= max(training target_cycle) for each fitting cell. Refit, outer test and separate calibration roles unchanged. The original archive source was executed in a temporary working directory, then the same partition was rerun with an issuance purge. Original Battery ZIP digest e585f9e9d31e4a35cb74b8d8c8ffb2b6e45f7e5d51641a552067d39b5743c3a6 verified. Eight BMW role partitions also checked: fit/tuning/calibration/test disjoint, union covers eight trips, refit exactly fit+tuning. This does not prove raw-source independence of physical vehicles.

| h | Original NASA outer test n | Removed inner tuning rows (4 folds) | Old/new pooled MAE pp | Old/new pooled coverage | Old/new pooled interval width pp | CALCE source tuning rows removed |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 612 | 0 | 0.4686948397 | 0.8774509804 | 2.0232785901 | 0 |
| 5 | 596 | 32 | 1.2591575681 | 0.8020134228 | 5.1775672477 | 12 |
| 10 | 576 | 72 | 1.6464475145 | 0.8020833333 | 6.6928006018 | 27 |

Original rerun matched archived prediction and interval values to max absolute difference 1.4210854715202004e-14. All 12 NASA fold model choices and pooled metrics unchanged after purge. All three source-only CALCE model choices remain drift_from_origin; on 16,800 external recorded-measurement forecasts MAE 1.1748618013/1.6552089613/1.9754552201 pp, coverage 91.0771/91.8958/91.7983%, widths 2.516262/6.352890/8.610104 pp. No new independent data, no model selection on outer test. Pooled widths here are not mean-cell widths reported earlier.

The actual patched repository file has Git blob 23ae617ee55793bb7a084babffff1ac496e1403d, matched locally reconstructed source. Four new local tests passed at h=1,5,10 and insufficient-history failure. Historical archived forecasts/protocols retained unchanged; future training records first tuning origin. The audit rerun used original archive functions with the same purge inserted in memory. Hosted full CI pending.

F02 remains PARTIAL: need verify Motor/IGBT held-out physical groups and actual feature provenance; Thermal timestamp/TTL and partition manifests; Charging target ascertainment, source interpolation provenance and availability; NC2023 exposure registry. Do not interpret a manifest alone as proof of leakage freedom. Primary raw NASA/CALCE extraction and raw Paderborn/IGBT waveforms may be inaccessible. No presentation work or global acceptance change.
