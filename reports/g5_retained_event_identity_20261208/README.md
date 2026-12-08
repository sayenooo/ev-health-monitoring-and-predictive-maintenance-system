# G5/C5 retained-export identity audit — 8 December 2026

Executed against all five original ZIPs (SHA-256 pinned). Scope is archived JSONL results, not new inference or a full canonical replay. PR #62 research CI 47987527637 passed and merged at 56bac055dbc3e77b355286127d2bf6e12c08ff43.

| Component | Export records |
|---|---:|
| Battery | 2403 |
| Motor | 8449 |
| Inverter | 1244 |
| Thermal | 205393 |
| Charging A | 402971 |
| Charging B | 155841 |
| Total | 776301 |

738782 available, 37519 unavailable, 22895 review flags, 15328 notifications (different source domains; not field fault counts). All 776301 passed the independent audit subset of common-contract checks: required fields, provenance, valid/unavailable semantics, decision flags, point estimate/interval validity, forecast issue and historical availability where supplied, and restricted charging event probability definition. This audit does not run the canonical adapter or certify every contract constraint, raw causal inference, or full lifecycle.

## Thermal collision
133 repeated legacy keys (component, asset, source, task, horizon, clock), all valid monitoring assessments followed by insufficient-data messages. No reversed per-key clock found. Exact archived Thermal scripts/verify_and_export.py lines 28–42 confirms that forecast assessment rows and input_quality_log rows are exported separately, both under the monitoring task. 14 of the overlapping assessments carry review flags, none carry notifications. Do not discard either event or treat missing input as healthy.

The audit derives an explicit event role without modifying the original payload: monitoring_assessment (valid Thermal monitoring record with issue and assessment clocks), input_quality (unavailable Thermal monitoring without those extensions), result (other). New key appends event role. All 133 collisions separated; zero repeated role-aware keys across the 776301 rows. Thermal role counts: 51709 assessments, 36185 quality messages, 117499 forecast results. Four local unit tests passed, including ambiguous role, invalid warning and future issue rejection. Script matches locally executed Git blob 1f598de585dc774b0d0a5e71d691e5856c84d425 if readback confirms; repository test import adapted for layout.

## Next gate
Port event role into the actual normalized result and warning/report consumers only after checking semantics and regression tests. A previous forecast assessment and current input readiness are not interchangeable state transitions. No runtime modification in this PR; no full G5/G6 acceptance, no model promotion or independent physical EV validation. Re-run canonical workflow with pinned environment and archives; PyArrow unavailable in the previous local Thermal run. The December 6 declared Linux scenario acceptance remains separately scoped.

```bash
python scripts/audit_archive_contract.py "<original ZIP directory>" --output archive_contract_results.json
python -m pytest -q tests/test_archive_contract.py
```
