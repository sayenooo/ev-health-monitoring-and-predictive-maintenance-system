# Charging B — prospective prefix protocol candidate

11 December 2026. Existing session-start model and original 30-minute target remain unchanged. This extension is not a trained model or a validated prediction capability.

## Admission

| Source | Observed publisher metadata | Decision |
|---|---|---|
| [Jiaxing Figshare v3](https://doi.org/10.6084/m9.figshare.28182251.v3) | Verified original transaction ZIP; start/end and technical end codes, no linked current-session measured time series in the existing feature pipeline | Session-start reference only. Request synchronized current/voltage/power/SOC samples, per-sample receipt clocks, activity state, end code and report clocks. |
| [Autosun / PolyU Mendeley v3](https://data.mendeley.com/datasets/c7gg94tmvz/3), [paper](https://doi.org/10.1038/s41467-025-67703-7) | 30 stations, nominal one-minute current/voltage/power and SOC, provider binary mixed battery-fault/thermal-disconnection labels. Long-session subset 21,175 sequences / 1,547,432 samples; processed release downsamples normal data. No confirmed exact technical termination event time, station/vehicle identity linkage or receipt timestamps in published column list. Long-session subset excludes early completed sessions by construction. | Candidate for separate retrospective charging-side fault screening; NOT_ADMITTED for existing 30-minute technical termination target or frozen Battery A. No bytes downloaded, labels inspected or scoring. |
| [ACN-Data](https://ev.caltech.edu/dataset) | Measured current and pilot signal series; technical end-code outcome not established | NOT_ADMITTED for target; possible separate telemetry schema evaluation. |

Do not join distinct providers by row position, fabricate report timestamps, treat binary battery label as technical termination or estimate population risk from downsampled controls without adjudication. Metadata access is not independent network validation.

## Candidate prospective design (freeze before outcomes)

- Landmark at 5, 10, 15 minutes after reported start; eligible only if the session is independently known to be active at that instant. Target remains a reported compatible technical-code termination strictly after landmark and at or before start +30 minutes. Remaining horizon 25/20/15 minutes; do not reinterpret it as rolling 30 minutes.
- Positive/competing outcomes and complete observation through start+30 must be independently documented. Exclude unknown ascertainment from scoring, report coverage and exclusions; do not label missing as negative.
- Input measured_at <= received_at <= issue, source-local session identity, explicit timezone, current A, voltage V, power kW, SOC %, maximum age/gap 120 s, minimum three observations. Abstain if insufficient, no interpolation or future outcome features. Code returns features only, no probability.
- Predeclare network/physical post and session grouping and forward time split, freeze outcome dictionary, fit/selection/calibration on development only. Compare prevalence conditional on landmark, a session-start baseline recalibrated on the same eligible development population, and prefix logistic/boosting. Do not compare unmatched test populations. Evaluate Brier, AP, ROC-AUC, recall, FPR, warning burden, lead time and coverage by landmark; retain 5% relative Brier usefulness criterion, no model promotion from exposed test outcomes. Separate cold-start and warm-history cases.
- Real model fitting, independent network evaluation and physical fault interpretation remain blocked until admission. The prefix implementation and tests use only synthetic inputs.

Reproduce synthetic tests: `python -m pytest -q tests/test_charging_prefix_features.py`.


## Landmark target construction extension

New `components/charging/scripts/charging_prefix_target.py` constructs outcome targets separately from causal prefix features. It preserves the existing six termination-code fields, with exactly three technical codes, and the fixed start+30-minute horizon. Requires independently known active status, explicit time zone, session-matched completion, actual report time and observation cutoff; incomplete follow-up, delayed reports and ambiguous codes yield unknown, not normal. Synthetic parameterized boundary tests in `tests/test_charging_prefix_target.py` and the focused CI workflow are committed. No model fit, new source outcome or external acceptance claimed. Korean commercial charging dataset DOI 10.1038/s41597-024-02942-9 contains 72,856 sessions, 2,119 chargers, but its published 16 columns omit termination reason and measured prefixes despite upstream OCPP alarm collection. Autosun release DOI 10.17632/c7gg94tmvz.3 has minute-level measurement prefixes and mixed battery-fault/thermal-disconnection labels, not exact 30-minute technical termination timestamps. Neither admitted. No substitution of targets. P0.8 and P0.9 PARTIAL.


## Executed Jiaxing landmark feasibility

[Actual aggregate receipt](../reports/p08_jiaxing_landmark_feasibility_20261211.json), run 48734573471 SUCCESS. Original ZIP SHA-256 and CRC passed; 441072 valid transactions. At 5/10/15 minutes, retrospective duration-conditioned eligible sessions 367248/347162/322109; positive technical codes ending by minute 30: 12488/8827/6270. Historical test calendar positive counts 4350/3163/2348. No actual prefix coverage or contemporaneous activity attestation, no report receipt clocks; no new network, no model fit. Duration used only for retrospective eligibility/outcomes, never features. [Scientific closure plan](BDAPP_P0_SCIENTIFIC_ACCEPTANCE_20261211.md).


## Autosun v3 publisher acquisition attempt

Publisher: [Mendeley v3](https://data.mendeley.com/datasets/c7gg94tmvz/3), DOI 10.17632/c7gg94tmvz.3, CC BY 4.0; [paper](https://www.nature.com/articles/s41467-025-67703-7). Publisher describes two preprocessed workbooks, including a >30-minute subset (21175 sequences, 1547432 samples). The release defines `end_time` as sampling time, not technical termination, and combines engineer-reported battery faults with temperature-triggered disconnections in `label`; stable vehicle and charging-post keys and event report clocks are not established from the description. Longer-session selection can remove early failures. No target substitution or external acceptance. New [bounded acquisition script](../scripts/acquire_autosun_v3.py) and [workflow](../.github/workflows/autosun-v3-acquisition.yml) registered to retrieve both XLSX files, compare publisher checksums where available and inspect workbook inventory; acquisition outcome pending. No payload or model score claimed.


## Autosun publisher payload acquired

[Run 48746748085](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48746748085) SUCCESS, job 149852191908; [actual acquisition receipt](../reports/autosun_v3_acquisition_20261211.json). Both publisher XLSX files downloaded (116643732 and 103137520 bytes), exact publisher SHA-256 and ZIP CRC verified. Eight worksheets each, 16 columns by declared worksheet dimensions. Temporary payloads removed. New full-workbook [session prefix audit](../scripts/audit_autosun_prefix_feasibility.py) uses frozen file and README hashes; checks sample IDs, transaction/owner keys, label consistency, sample clocks and retrospective signal-prefix coverage at 5/10/15 minutes. Workflow registered; actual schema and counts pending. Publisher column documentation: https://data.mendeley.com/datasets/compare/c7gg94tmvz. No physical EV or station identity, actual technical termination or receipt-clock claim. No model fitting, no independent validation; P0.8/P0.9 remain PARTIAL.


## Autosun full-workbook prefix feasibility — executed

[Run 48747147924](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48747147924) SUCCESS, job 149853539588, [actual receipt](../reports/autosun_prefix_feasibility_20261211.json). Exact publisher workbook and README hashes checked. All 8 sheets share the 16-column schema; 1556000 rows, 31449 distinct transaction IDs, 27 source owner codes, no transaction IDs shared across owner codes. Constant binary session labels: 25769 zero, 5680 one. Repeated sample ID instances 272351; 6534 sessions with repeated sampling clocks, 4543 with backward file ordering, one negative elapsed row. Clean clock/constant-label subset 24914 sessions (file-order reversals alone not excluded; timestamps sorted for prefix checks). Retrospective usable prefixes at 5/10/15 minutes: 20455/19470/18481, label-one counts 1164/859/699. No raw missing cells. These are observed-through-landmark subsets, not known-active prospective cohorts; binary label has no adjudicated incident clock or compatible technical termination category. Do not infer station IDs from owner codes or treat label-zero as adjudicated healthy controls. No training or external acceptance. P0.8/P0.9 remain PARTIAL.


## Autosun duplicate-clock sensitivity — registered

[Audit script](../scripts/audit_autosun_duplicate_clocks.py) and [workflow](../.github/workflows/autosun-duplicate-clocks.yml) compare repeated sampling clocks within source-owner/transaction keys. The exploratory sensitivity arm may collapse rows only when every non-ID payload value agrees; any conflicting payload excludes the whole transaction. Strict cohort parity (24914 transactions, 20455/19470/18481 usable prefixes) required before reporting sensitivity counts. No source modification, replacement of the original strict cohort, target substitution or model training. Actual execution result pending. Duplicate-clock reconciliation cannot establish compatible technical termination, physical identity or true receipt clocks.


## Autosun duplicate-clock sensitivity — executed

[Run 48747973141](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48747973141) SUCCESS, [receipt](../reports/autosun_duplicate_clocks_20261211.json). All 267281 repeated-clock row instances match the first row's non-ID payload exactly; all 6534 affected transactions have only identical duplicate payloads. Strict cohort reproduced, sensitivity cohort 31448 of 31449 transactions. Usable 5/10/15-minute prefixes 25498/24208/22935, including 1726/1258/997 binary label-one sessions. This is a separate retrospective sensitivity arm, not an independently adjudicated fault cohort. No model trained or original data changed.

## Korean commercial charging release — schema discrepancy

Two acquisition runs (48748210325 and 48748293340) passed pinned publisher MD5 checks for the CSV and Code ZIP but failed initial schema assumptions. Actual CSV header contains 13 columns: UserID, ChargerID, ChargerCompany, Location, ChargerType, StartDay, StartTime, EndDay, EndTime, StartDatetime, EndDatetime, Duration, Demand. No explicit session ID, technical termination or measured prefix. Revised audit checks this exact header, counts composite keys and exact duplicate rows without equating composite keys with physical identity. New execution pending. A request for linked OCPP data is drafted, not sent. P0.8/P0.9 PARTIAL.
