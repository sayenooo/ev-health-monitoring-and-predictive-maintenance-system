# P0.8/P0.9 — external charging cohort decision, 2026-12-11

Scope: compatible **reported technical termination** after a 5/10/15 minute landmark through minute 30, with measured prefixes for P0.8 and an independent physical network for P0.9. No change to the frozen target, threshold, or historical scores.

| Source | Evidence actually obtained | Disposition |
|---|---|---|
| Jiaxing | Original archive and historical temporal evaluation verified; no measured session prefix or independent network | Development only |
| Autosun v3 | Publisher SHA-256 matches both workbooks; full audit 31,449 transactions; exact-clock sensitivity 31,448; 25,498 / 24,208 / 22,935 usable retrospective prefixes | Auxiliary telemetry research only: mixed binary label, sample clock not termination clock, no stable physical station/vehicle crosswalk |
| Korean commercial charging v1 | Original CSV and code ZIP publisher MD5 verified; 72,856 rows, 2,119 charger IDs, 2,337 user codes, two company codes; actual 13 columns, 13 exact row duplicates, 15 repeated composite key instances; no published measured prefix or technical termination | Request linked OCPP logs; not admitted |
| SFU-EVP (Canada, ChargePoint) | Publisher repository README and download script inspected, data/log folders contain only .gitkeep, analysis/Sessions.csv exists (6,563,112 bytes, Git blob d71e205a68058f3500b745c749daf7afcec1073e). README documents Alarms.csv and Sessions.csv at IEEE DataPort, requires authorized credentials | Promising candidate; no alarm payload acquired; legitimate access needed |
| Caltrans ZEV 30-30 (US) | Peer-reviewed paper reports 54 DC fast chargers at 36 locations; source Excel supplied by Caltrans; attributes EVSE ID, OCPP session ID, start/end clocks, starting/ending SOC, session end type | Promising P0.9 source; no downloadable original verified; ask data custodian. Measured prefix not established |

## Primary evidence

- Korean release: [publisher](https://doi.org/10.6084/m9.figshare.22495141.v1), [article](https://doi.org/10.1038/s41597-024-02942-9), [executed audit](../reports/korean_charging_public_release_20261211.json), run 48748555474, job 149858260367, revision ff84c534f3e079f266b20314f035aa756b8ca0fe. The actual header differs from paper description; audit uses source-scoped composite keys only, not actual session IDs.
- Autosun [full audit](../reports/autosun_prefix_feasibility_20261211.json), [duplicate sensitivity](../reports/autosun_duplicate_clocks_20261211.json).
- SFU [publisher repository](https://github.com/sfu-bigdata/EVDataset), [README](https://github.com/sfu-bigdata/EVDataset/blob/main/README.md) Git blob f5371fc33fdd871adfbd37aabaebfde248c35442; [download script](https://github.com/sfu-bigdata/EVDataset/blob/main/download_public-dataset.py) Git blob cb3d43b7e940d08215d3ba7b7fca7390ae8cd915. Author documentation explicitly requires DataPort credentials for listing; no anonymous bypass attempted, no external code executed. Alarm correlation does not by itself prove technical termination or complete incident reporting. Public analysis Sessions.csv has not been read. No physical independence or outcome admission.
- Caltrans Gamage, Jenn, Tal, [Novel Methodology to Measure the Reliability of Public DC Fast Charging Stations](https://doi.org/10.1177/03611981241244798). Table 2 and Data Preparation show the relevant source attributes, not a release commitment. Brand-specific error codes require owner-approved mapping; energy-based no-charge classifications are not interchangeable with the HealthCar target.

## Admission decision

None of these additional sources is admitted for scoring. Required: stable source-scoped physical charger/network identifiers, session linkage, explicit comparable technical end-code mapping, normal/competing outcomes and complete ascertainment, actual or documented receipt clocks, lawful access, and a frozen development/selection/calibration/test protocol. For measured prefix features additionally require as-of measurements and documented units. Do not replace the target with generic alarm occurrence, low energy, or sequence-level binary battery fault. Existing Korean and Autosun outreach drafts remain unsent.

P0.8 PARTIAL; P0.9 PARTIAL. Acquisition and source screening complete only within the documented scope. No new model fit or external score.


## SFU public session snapshot — executed

[Audit receipt](../reports/sfu_public_sessions_20261211.json), run 48749088016 SUCCESS. Publisher Git blob and exact bytes verified at upstream revision 1d97623ffe53db86b75c218a8e0e185fb67f57d8. Aggregate findings: {"counts":{"rows":34944,"valid_positive_duration":34944},"stations":13,"ports":26,"overlaps":4,"eligible":{"5":30563,"10":29999,"15":29519}}. Public session snapshot lacks a verified technical termination target and measured prefix. Author repository matching uses station/port and strictly interior alarm timestamps, with first-match fallback for overlapping sessions; this is not causality or complete outcome ascertainment. Authorized access request drafted to corresponding author, not sent. Full Alarms.csv not acquired. P0.8/P0.9 remain PARTIAL.


## Caltrans owner-access route and end-code admission guard

Primary article [Table 2 and Error Codes](https://journals.sagepub.com/doi/10.1177/03611981241244798) confirms original Excel of 32 variables and raw session-end type, with brand-dependent meanings (39 distinct error codes for brand A and 11 for brand B within persistent-error subsets). These counts are not the entire codebook and must not be used as a label dictionary. Missing SOC/voltage occurs when vehicle communication fails. Payment, emergency stop, unknown/no indication, and technical reasons require owner-approved distinct outcome mapping; generic no-charge <=1 kWh or persistent visit failure is not a compatible termination outcome. Ask for all attempts, raw codes, exact time semantics, reporting clocks, source-scoped charger/port/network IDs, observation coverage, permission and a versioned payload. No source data or code mapping acquired. UC Davis coauthor Alan Jenn's institutional contact is documented at https://stepsplus.ucdavis.edu/people/alan-jenn ; inquiry prepared in Gmail, NOT sent. Alternative official agency route: https://dot.ca.gov/online-services (Request for a Public Record); not submitted. CEC https://www.energy.ca.gov/programs-and-topics/programs/clean-transportation-program/ev-charger-data-and-reliability-standards distinguishes required OCPP submissions from public access; individual charger utilization may be confidential. No attempt to access restricted data. No external scoring. P0.8/P0.9 PARTIAL.
