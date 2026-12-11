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
