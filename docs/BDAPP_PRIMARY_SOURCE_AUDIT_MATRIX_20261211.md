# Primary-source evidence matrix — 11 December 2026

Supplement to [Master Plan reconciliation](BDAPP_MASTER_PLAN_RECONCILIATION_20261211.md). Scope: source integrity and preparation reproducibility only, not full component acceptance. Distinct physical assets and targets must not be combined into a fictional vehicle.

| Direction | Executed source evidence | Status and remaining gate |
|---|---|---|
| Battery A | External-source admission screening and overlap checks; [source update](BDAPP_BATTERY_EXTERNAL_SOURCE_UPDATE_20261211.md) | Independent eligible fault cohort not admitted; no new model promotion. |
| Battery B | [Primary capacity provenance](../reports/battery_primary_capacity_audit_20261211/README.md); NASA mirror fields and CALCE archive matches | NASA original publisher ZIP and full chronology unresolved; independent EV pack evidence required. |
| Motor A | [Raw audit](../components/motor/results/paderborn_full_raw_parity_20261211.json): 12/12 archives, 960 MAT, 952 retained, all 18 features match. PR #163 adds matched duplicate sensitivity and global exact fingerprint scan. | Raw parity merged; sensitivity and cross-bearing results pass, final PR CI pending; no traction-motor validation. |
| Motor B | [PR #159](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/159): 7534 pinned mirror CSVs, 7532 retained, exact duplicate groups zero, feature parity | Merged; publisher bytes and source units not independently verified; original negative baseline comparison retained. |
| Inverter A/B | [PR #162](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/162): official NASA inner ZIP, 258 entries, exact frozen cohort and task-card hashes | Merged; outer mirror unavailable, no independent field validation. |
| Thermal A/B | [PR #164](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/164): 4 vehicles, 12979804 raw rows, exact grid hash, 169208 eligible targets, 36 checks | Merged; no cooling fault outcomes or actuator channels. |
| Charging A | [PR #165](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/165): 3 pinned OSF artifacts, 313 CSVs, 4061379 rows, exact frozen grid hash, 237582 independent alignment checks | Raw preparation pass; PR not merged; no physical EV/EVSE IDs or fault validation. |
| Charging B | Same PR, 2 pinned Figshare ZIPs, 441077 raw / 441072 valid, 155841 test sessions and 17854 positive targets; chronological identity checks | Source and count checks pass, regenerated feature Parquet SHA-256 mismatch; value parity and root cause unresolved. Existing historical replay results unchanged. |

No global acceptance flag has changed. The remaining Master Plan G2/G4/G6 independent-data, useful performance, uncertainty calibration and full field-integration gates remain separate. No raw third-party records or private identifiers are published by these audits. Verify PR CI and the private Charging B table comparison before declaring preparation parity complete.
