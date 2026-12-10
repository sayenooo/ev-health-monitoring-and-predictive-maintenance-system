# F12 — external validation admission and source acquisition

Metadata reviewed 10 December 2026. No source rows accessed, no new fit or score, no access request sent. Full scientific acceptance remains false.

## Source verification

| Candidate | Verified publication evidence | Admission decision |
|---|---|---|
| [AITO/Seres, Liu et al.](https://www.mdpi.com/2313-0105/12/7/245) | 60 EVs, 50 with voltage outliers, 10 normal, 142 reported events. Data statement directs inquiries to corresponding author. | REQUEST_ACCESS; distinguish voltage-threshold outcomes from adjudicated service/fault events. |
| [Battery Data Commons 515 EV](https://batterydatacommons.org/dataset/?category=field&id=bdc_000241) / [Cao et al.](https://www.nature.com/articles/s41467-025-56832-8) | Matching 515 vehicles and 18.2 million entries; Cao is previously investigated in HealthCar. | NOT a newly independent source; resolve exact version, subsets and non-overlap. |
| [Nature Energy cell inconsistency](https://www.nature.com/articles/s41560-026-02131-5) | 116 passenger cars and 17 buses, 587.5 million processed rows; telemetry and fault alarms described. Full access statement not retrieved. | METADATA_ONLY; alarms are not adjudicated failures. |
| [Caltrans 30-30](https://doi.org/10.1177/03611981241244798) | Article describes charging-event data obtained from Caltrans staff, station identifiers and session end types. | REQUEST_ACCESS; compatible code mapping and reporting timestamps not established. |
| [Tennessee charging excerpt](https://huggingface.co/datasets/shadenn/EV_Charging_demand) | Dataset card lists station/provider identifiers, UTC start/end, session_error, Jan 2024–Jan 2025. Viewer reports inconsistent CSV fields. | METADATA_ONLY; provider authorization, completeness, error semantics and reporting clock not confirmed. |
| [ACN](https://ev.caltech.edu/dataset) | Session API with station IDs, timing and energy. | BLOCKED for exact technical end-code target as documented; energy proxy is not a fault label. |
| [Jiaxing](https://www.nature.com/articles/s41597-025-04982-1) | Original Charging B data family with termination reasons. | DEVELOPMENT_RELEASE; never relabel station holdout as new network. |

## Battery A: before opening independent outcomes

Use existing `scripts/preflight_external_ev_cohort.py`. Request deidentified but persistent EV/pack identities, dates and clocks, raw channel/unit/sampling contract, dated independent repair/inspection outcome and controls, source coverage, license and overlap evidence. Do not send private vehicle identifiers to GitHub. Verify model input compatibility and freeze model, preprocessing, threshold, horizon, abstention rules and an independent review before accessing outcomes. Existing v14 does not meet recall gates; no promotion or external score implied. A new voltage-only task must be registered separately and cannot silently substitute for the existing model.

## Charging B: fixed admission and analysis plan

The original target is a reported technical termination code within 30 minutes of session start, not physical failure. Require a documented mapping of provider end codes to the original categories; unknown or unmapped outcomes are not normal. Report coverage and exclusions. Verify time zones, report availability, observation cutoff, normal and failed sessions, site/post identity and cross-source independence. Require exact original feature and model compatibility for direct frozen transfer; otherwise register a new model-development task.

Before outcomes are opened, freeze original model and baseline artifacts, feature schema, fitted calibration, decision threshold and reporting plan, with hashes. No test-network recalibration or threshold selection in direct transfer. History is allowed only for completed, reported events strictly before issuance; no current-session duration, energy, termination code, or future aggregates as features. Separate cold-start from warm-history analysis. Apply source coverage and label censoring rules defined before evaluation.

Report Brier, Brier skill relative to frozen baseline, ROC-AUC, AP, precision, recall, FPR, alert fraction, unavailable fraction, per-station sample counts and errors. Preserve 5% Brier improvement criterion, original decision policy and all negative results. Alert fraction is not FPR. Include station-cluster uncertainty when sample supports it. Avoid attribution of EV faults from station end codes.

New metadata-only admission CLI:
```bash
python scripts/preflight_external_charging_network.py --claims examples/g6/caltrans_metadata_claims.json
python -m pytest -q tests/test_external_charging_network.py
```
Example is intentionally BLOCKED (exit 1). All-true declarations yield REQUIRES_INDEPENDENT_REVIEW (exit 0), not permission to open labels and not scientific acceptance. The tool cannot authenticate claims or read raw sources. Invalid JSON or schema returns exit 2.

## Requests for access (drafts, not sent)

AITO: ask the corresponding author whether deidentified longitudinal telemetry for the 60 EVs can be shared for noncommercial academic external validation, including event dates, adjudication method and normal controls, raw voltage/current/temperature/SOC and operating-condition channel definitions, clock and sampling information, and license conditions. Request metadata first without held-out outcomes.

Caltrans: ask the authors/data custodian for deidentified session-level records from the 30-30 project, including stable station/post IDs, plug-in/start/end timestamps, reporting timestamps, original termination reason dictionary, unsuccessful as well as successful sessions, observation window and data-use terms. Request a schema/sample without held-out labels first.

Both requests must disclose that the current project is a source-separated academic research prototype, not a deployed diagnostic system. Do not request personal identifiers, payment records, exact VINs or customer information.

## Remaining blockers

No approved eligible independent Battery A cohort or Charging B network. No external performance scores calculated. New engineering code is admission-only; full G5/G6 acceptance and model promotion remain false. F11 legacy saved-tree check is tracked independently.
