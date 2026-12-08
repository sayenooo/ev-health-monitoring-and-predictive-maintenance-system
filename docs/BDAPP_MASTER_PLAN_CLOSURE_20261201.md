# BDAPP — Master Plan v2.0 closure checkpoint (2026-12-01)

> Historical 1 December checkpoint. Current scoped G5/G6 engineering acceptance and remaining gates are recorded in [M01 status, 8 December](BDAPP_MASTER_PLAN_STATUS_20261208.md). The legacy _009 receipt and independent scientific acceptance remain open.


Scope: this is the BDAPP research repository, not HealthCar-IOT. This checkpoint consolidates existing evidence; it does not change models, thresholds, raw data, or acceptance flags. Master Plan v2.0 (2026-10-19) separates research execution, engineering readiness and independent EV validation.

## G1–G6 evidence ledger

| Gate | Evidence | Decision / remaining acceptance |
|---|---|---|
| G1 | [Ten A/B branches](../plans/capability_registry.csv) | Research coverage established. Verify each task card has inputs, target, domain, output and subplan link. |
| G2 | [Five source packages](../components/research_packages.json), [component milestones](COMPONENT_MILESTONES.md) | Original package preflight passed 5/5. Consolidate five passports (units, physical grouping, labels, time coverage, provenance); independent field evidence remains open. |
| G3 | [Normalized result contract](COMPONENT_RESULT_API.md), [runtime inventory](RUNTIME_OUTPUT_INVENTORY.md) | Source identity, clock, horizons, quality, availability and original advice retained. Check common warning-policy behavior across the supported scenario. |
| G4 | [Milestones](COMPONENT_MILESTONES.md), [v11](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/37), [v12](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/38), [v13](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/39) | Ten research branches executed. Negative comparisons retained. Do not promote a model selected on outer test outcomes. Independent validation open. |
| G5 | [12-step historical verification](../reports/full_component_check_20261113/README.md), [Windows replay PR #30](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/30), [receipt checker PR #32](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/32) | Original-source two-run match recorded in local transcript. Saved run trees not reattested in this review; full G5 remains open. |
| G6 | [G5/G6 checklist](../plans/RESEARCH_PROTOTYPE_G5_G6.md) | Scoped reproducibility reported, but complete scenario robustness, timing, warning lifecycle, final report and demo are open. Independent physical-EV acceptance remains separate and open. |

## Consolidated A/B results

| Branch | Source / evaluation | Result | Boundary / action |
|---|---|---|---|
| Battery A | BMW whole-trip; NC2023 known development vehicles | BMW MAE 1.420 V vs electrical Ridge 1.143 V; v11 recall/FPR by profile 70.00/7.74%, 56.25/6.06%, 66.67/7.69% | v13 below; no independent external EV evaluation. |
| Battery B | NASA held-out laboratory cells; INL four VINs | NASA +1 recorded cycle MAE 0.4687 pp vs persistence 0.5660 pp (equal to drift); INL 2.304 Ah vs 4.200 Ah | INL 216–406 day horizons; not live pack SOH/failure date. |
| Motor A | Paderborn 12 held-out bearings, 952 examples | Macro F1 vibration 0.748, currents 0.631, fusion runtime 0.619 | Laboratory classification only. |
| Motor B | PRONOSTIA held-out bearings, +300 s | MAE 0.04732 vs better baseline 0.04069; interval coverage 81.8% | Retain negative comparison; assess baseline as supported default, not RUL. |
| Inverter A | Four laboratory IGBT devices | MAE 0.1240 V vs 0.1265 V; 80.9% coverage | Improvement below 5% criterion. |
| Inverter B | Same domain, nominal +60 s | MAE 0.1234 V; persistence selected in every fold | Not physical inverter failure. |
| Thermal A | Four CUPRA Born, 10 s | MAE 0.286 C vs 0.292 C | Improvement below 5% criterion; cooling fault labels absent. |
| Thermal B | Four CUPRA Born, +30/60/120 s | MAE reductions 17.2/25.9/34.1% | Temperature forecasting, not diagnosed cooling failure. |
| Charging A | Controlled current response | MAE 0.1083 A vs 0.1100 A | Improvement below 5% criterion. |
| Charging B | 155,841 chronological test sessions; 92 known stations | Brier 0.08010 vs 0.09096; warning precision/recall 51.1/42.3% | Technical termination code, not physical fault. Unseen-station validation open. |

Metrics remain source-specific; no aggregate accuracy or vehicle health score. Consolidation does not replace original protocols. RMSE, interval width, episode-level lead time and false-alarm burden must be checked per applicable task; missing labels prevent verified physical-fault FPR.

## Battery development updates outside main

- v11: all three profile-specific development models fitted and replayed on 347 previously exposed vehicles; 66 targeted tests passed. Three numerical-boundary abstentions; no independent validation or threshold change. [PR #37](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/37).
- v12: 160 fits on 347 previously exposed vehicles; primary recall 60.00%, 50.00%, 55.56%. Negative result, no promotion. [PR #38](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/38).
- v13: 240 fits, 149 previously exposed brand2/brand3 vehicles, 222,460 QC-clean snippets. Primary brand2 recall 62.50%, FPR 6.06%, AUC 0.7595, AP 0.6814; recall gate fails. Brand3 recall 77.78%, FPR 6.59%, AUC 0.9505, AP 0.5163; numerical development gates pass. Brand1 not evaluated. Standalone brand2 transient-logistic 75% recall is post-hoc, not a promoted policy. [PR #39](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/39).

## G5 evidence recovery (first action)

The original 2026-11-14 Windows transcript reports 899 passed, 22 skipped, 5 warnings, two completed original-source runs and status matched. It explicitly retains g5_full_acceptance=false, g6_independent_ev_acceptance=false and independent_physical_ev_fault_validation=false. The underlying saved report and streams are not available in this review. No new reattestation or model run was executed.

Use the existing read-only verifier on the exact audit branch at commit 4bdcf2f4229e835bde9b7132b63e1ed8d82d3dc8. On Windows PowerShell, from a fresh directory outside the evidence:

```powershell
cd "$HOME\Documents"
git clone --branch audit/g5-saved-receipt-20261114 https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system.git HealthCar-BDAPP-G5-Verify
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
cd HealthCar-BDAPP-G5-Verify
git checkout --detach 4bdcf2f4229e835bde9b7132b63e1ed8d82d3dc8
if ($LASTEXITCODE -ne 0) { throw 'Checkout failed' }
$python = "$env:LOCALAPPDATA\HealthCar-g5-pinned-python312\Scripts\python.exe"
$evidence = "$HOME\Documents\HealthCar_g5_two_runs_009"
if (!(Test-Path -LiteralPath $python -PathType Leaf)) { throw 'Pinned Python missing' }
if (!(Test-Path -LiteralPath "$evidence\two_run_summary.json" -PathType Leaf)) { throw 'Saved receipt missing; do not regenerate or overwrite evidence' }
& $python scripts\verify_g5_saved_receipt.py --output-root $evidence
if ($LASTEXITCODE -ne 0) { throw 'Saved evidence did not reattest' }
```

Expected success: status=verified_scoped_engineering_reproducibility, runs_reverified=2, separate_original_sources=5. This checks persisted bytes and provenance without rerunning models. If absent/corrupt, recover original output trees first; do not reconstruct receipts from transcript. Keep all private streams and source archives out of Git. The strict original verifier does not execute lab_soh_forecast in the common runtime scenario; report that as a separate Battery workflow.

## Next gates (in order)

1. Capture actual saved receipt verification result. Keep the original output trees intact.
2. Review PR #30/#32 and their exact code/dependency revisions; separately review battery PRs #37–39. Do not merge the entire stacked history without regression review. Hosted CI failure is not a pass.
3. Build a BDAPP read-only research demo over the verified source-separated output inventory, with each A/B branch, model/baseline comparison, domain, availability and evidence. Show unavailable results rather than inventing data. Do not import IoT acceptance counts as BDAPP evidence.
4. Exercise integrated missing/invalid/duplicate/out-of-order/recovery paths, warning grouping/closure and causal availability; measure offline duration/workload and identify hardware. No physical live latency claim.
5. Publish the system verification report, reproducible demo, final academic report and slides. Distinguish engineering prototype completion from the independent scientific gaps.

This checkpoint is a documentation increment, not full G5/G6 acceptance.
