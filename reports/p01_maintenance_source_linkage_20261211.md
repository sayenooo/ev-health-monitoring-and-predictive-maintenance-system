# Primary maintenance-source linkage audit — 11 December 2026

**NO_ADMISSION.** Actual publisher CSV audit [run 48798551404](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48798551404), job 150030088326, source head 3123b85692e1e40e3b73c7d5336442e8b71dbcd7; SUCCESS at 14:05:14 UTC. DOI 10.17632/r98g7g6k5t.1.

| Publisher file | Bytes | SHA-256 |
|---|---:|---|
| vehicle_fleet.csv | 186673 | 1e526b8ea85c546dd24df10b19977d2b90af5736ab2d63576f0f2e6183430d19 |
| fault_events.csv | 8952818 | 29da3f0849e65dfecd70f9f861b18d1cabc31f12b81ccd56e0c401824b1a06b1 |

936 fleet rows and 29,431 fault-event rows. Each file contains 936 distinct vehicle keys and 19 model keys. Exact intersection of vehicle keys: **0**. Exact intersection of model keys: **19**. Zero missing vehicle-key rows in either table. The events include occurrence_date, fault_system, fuel_type and sensor/engine summary fields. These do not verify pre-event traction battery telemetry or physical identity. Matching model identifiers cannot link specific physical vehicles. No raw CSV published, no model evaluation, no independent cohort admitted. The historical #212 screen is supplemented by this actual primary audit; original v14 metrics and scientific thresholds remain unchanged.


[Canonical structured aggregate receipt](p01_maintenance_linkage_20261211.json) retains the full logged schema, hashes and workflow metadata. Both documents describe the same audit, not separate acquired cohorts.
