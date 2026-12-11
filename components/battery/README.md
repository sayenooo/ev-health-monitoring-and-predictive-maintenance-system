# Battery research and active EV validation

**1 November 2026: Battery EV Validation remains ACTIVE.**

Start with the [29 October development checkpoint](ev_validation/GITHUB_CHECKPOINT.md): NC2023 v7–v9, source/error audits, DTI schema and the next conditional-response draft. Full component acceptance is pending; all 347 NC2023 EVs are disclosed development data, and v9 recall is below 70% in every profile.

A separate [INL reference-capacity result](evidence/research_report_ru.md) remains **PASS_SCOPED** on four VINs: MAE 2.304 Ah vs 4.200 Ah persistence at tested 216–406 day horizons. It is not live SOH or a failure-date prediction.

## Initial research retained

- [Original summary (RU)](README_RU.md).
- [Evidence and reproduction guide](README_EVIDENCE.md).
- [Battery subplan](../../plans/01_battery_subplan.pdf) and [master plan](../../plans/00_master_plan.pdf).

A: BMW i3 pack-voltage estimation on eight road trips; selected MAE **1.420 V** vs electrical Ridge **1.143 V**. Statistical review flags are not confirmed failures.

B: NASA laboratory SOH forecasts at +1/+5/+10 cycles and CALCE laboratory interval checks. These cells are separate physical assets from the BMW vehicle.

C1–C6 execution refers only to those selected tasks. Current anomaly development and scoped capacity evidence have their own acceptance boundaries.

## Reproduce the initial experiment

From this directory in a dedicated environment:

```bash
python -m pip install -r requirements.txt
python scripts/fetch_sources.py
python scripts/run_battery.py
```

The full repository is required: six laboratory modules are shared from root `src/healthcar/`. Byte-identical component copies were removed during cleanup. Raw third-party inputs are fetched with fixed Git blob checks; large generated traces are not bundled.

Use the separate pinned environment and verification commands in the [EV checkpoint guide](ev_validation/GITHUB_CHECKPOINT.md) for the current work. See [next research gates](../../plans/NEXT_RESEARCH_GATES.md).

## 11 December 2026 — primary capacity provenance follow-up

The [Battery B capacity audit](../../reports/battery_primary_capacity_audit_20261211/README.md) reproduced all 636 historical discharge capacities in order from four revision-pinned NASA MAT copies, to six decimal places. The official publisher ZIP returned HTTP 403, so mirror identity and capacity-field parity are verified, not original publisher archive identity or independent current integration. The original model, results, and laboratory-only scope are unchanged. CALCE reconstruction from all six official-linked archives reproduced 5,662/5,662 historical capacities (152 workbooks, 1,767,528 source rows). Two duplicate Channel-table groups in CS2-35/38 account for 100 excess extraction records; chronology remains partial. The completed 5,562-record sensitivity replay shows identical aggregate metrics on matched original forecast pairs. Pooled metric changes reflect evaluation composition; the historical source and model are retained. Battery A external cohort audit and cross-brand transfer results are separately documented in [targeted overlap recheck](../../reports/evbattery_targeted_recheck_20261211/README.md) and [conditional response study](../../reports/nc2023_shared_conditional_response_20261211/README.md). No additional independent field validation or model promotion.


## 11 December — full chronology and external NASA checksum corroboration

Run [48721504621](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48721504621), revision b44d6df3e749f02ee28d27dd3ecf2afc9f2e7141: all six CALCE matrix jobs succeeded, nine unit tests per job. All six archive hashes matched prior observed pins. All 152 workbooks (1,767,528 rows) screened within each cell; exact parsed Channel duplicates account for two workbooks and 11,535 rows. The derived 150-workbook timeline (1,755,993 rows) has zero retained interval overlaps, touches, invalid timestamps or backward steps under the implemented checks. PASS_SCOPED for observed retained per-cell timestamps, not physical identity or cross-cell/partial-content duplicate adjudication. Historical CSV and model unchanged. NASA job failed acquisition: five S3 URL variants returned HTTP 403; four unit tests passed. A third-party manifest at https://lemonergy.com/data/ageing/nasa-pcoe/manifest.json reports publisher download on 2026-11-12; all four relevant MAT SHA-256, sizes and discharge counts match our earlier actual mirror log. This corroborates raw MAT identity conditional on the external manifest's claims, not an official checksum or direct publisher ZIP verification. Direct NASA archive and raw-current integration remain unverified. See the two JSON receipts in reports/battery_primary_capacity_audit_20261211/. No independent field or global scientific acceptance.


## NASA independent measured-current reconstruction — 11 December

[Run 48722074545](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48722074545), job 149770645864, revision bfa7f3059582e395a48714275ae79d885b84668b: SUCCESS; nine tests passed. All four revision-pinned MAT SHA-256 checks passed; 636/636 discharge vectors valid, no duplicate time steps. Negative signed trapezoidal integration of Current_measured over recorded Time (no clipping, sorting or extrapolation) gives MAE 0.01301749 Ah, bias +0.01301749 Ah, maximum absolute error 0.02802151 Ah against the MAT Capacity field. Predeclared secondary diagnostic integrating to the first measured 2.7 V crossing (linear interpolation) covers 636/636 cycles: MAE 0.00343157 Ah, bias -0.00343157 Ah, maximum absolute error 0.01119805 Ah; 624/636 within 0.01 Ah, 95/636 within 0.001 Ah. Thresholds are descriptive, not manufacturer accuracy or acceptance criteria. NASA catalog describes Capacity to 2.7 V (https://catalog.data.gov/dataset/li-ion-battery-aging-datasets). Residual systematic bias remains; the exact publisher integration convention is not established. See nasa_current_integration_workflow_log_result.json in the capacity audit report directory for per-cell aggregate metrics; full per-cycle artifact was uploaded but not independently verified. Historical CSV/model unchanged. No new scientific acceptance; direct publisher ZIP remains unavailable.


## Final computational reconstruction — 11 December 2026

Executed [signed discrete cutoff run 48722416745](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48722416745) (11 tests) and [external-method run 48722508805](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48722508805), job 149772100750, revision 2d4aef6b3f5b59712c1ca2570ea57633423c107d (12 tests), both SUCCESS. All 636 discharge vectors valid. External method from CellTwin revision 7f8836785667541ec0128d911770781d4e7b4de1: integrate discharge-only measured current by trapezoid through first loaded sample strictly below 2.7 V, rest threshold 1 mA. MAE Ah: full signed 0.0130174904053; interpolated signed 0.0034315737133; discrete signed 0.00000125047567215; external discharge-only 0.00000111382701157. External method maximum absolute error 0.0000155082436435 Ah; maximum relative error 11.430738 ppm; all 636 within 20 ppm (descriptive tolerance, not a pre-existing scientific gate). All 636 reach cutoff. This is empirical numerical reconstruction, not proof of the official algorithm or instrument accuracy. No target fitting or model refit. Three third-party publications report the same outer archive SHA-256 (Lemonergy manifest, CellTwin pinned documentation, https://huggingface.co/NeerajCodz/aiBatteryLifeCycle/blame/main/dataset.json); independence of these reports not adjudicated. Direct publisher bytes remain unverified; official NASA Open Data catalog lists no downloadable resources and names the custodian (https://data.nasa.gov/dataset/li-ion-battery-aging-datasets). Computational portion of P0.3 PASS_SCOPED; strict P0.3 remains PARTIAL pending publisher archive access and official calculation confirmation. Historical data and all model decisions remain unchanged. Per-cycle artifact uploaded; aggregate receipts decoded from actual logs, artifact bytes not independently checked.
