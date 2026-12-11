# F11 — remaining Master Plan gates and external source screening

Reviewed main 1900f0c46fec158cbfd00a4b99f39f90773c9625 on 10 December 2026. This increment does not train, score, or attest fresh source runs. It separates current engineering evidence from historical audit requests.

| Requested work | Evidence at reviewed revision | Disposition |
|---|---|---|
| Five G2 passports | [Existing passports and plan audit](BDAPP_PLAN_AUDIT_20261202_RU.md), [M01](BDAPP_MASTER_PLAN_STATUS_20261208.md) | Research documentation present; missing primary lineage and independent field labels remain. |
| G5/G6 | [F06](BDAPP_F06_FINAL_ACCEPTANCE_20261210.md), [continuous F07](../reports/f07_continuous_final_run_20261210/README.md) | Five originals, 18 streams, 560329 Charging outputs, two NASA hashes, 22 histories and rollbacks; scoped engineering only. |
| Saved legacy _009 trees | [Existing strict comparator](../src/healthcar/g5_reproducibility.py) | New CLI below; actual retained run trees are not available in this review. |
| G6 scenario robustness | [F07 interruption/restart](../reports/f07_interruption_recovery_20261210/README.md), [F05](../reports/f05_unified_journal_20261210/README.md) | Early interruption and fresh restart demonstrated, not exhaustive stage failure or in-place resume. |
| Battery A | [M04](BDAPP_BATTERY_VALIDATION_M04_20261208.md), [F07 v14 evidence](../reports/f07_local_original_source_evidence_20261210/README.md) | All three v14 recall gates fail; 347 development EVs exposed. No retuning or promotion. |
| Charging B | [Station transfer](../reports/charging_station_transfer_20261208/README.md) | 19 posts excluded from model fit, selection and calibration; 35372 test sessions, logistic Brier 0.07425124 vs 0.08002927 history baseline, AUC 0.77103714. Same previously exposed release, warm history, not independent network. |

## Reattest retained canonical trees

For a Windows _009 directory containing the original two-run receipt, use the [receipt-aware procedure](BDAPP_WINDOWS_REPLAY_REATTESTATION.md).

Run locally on the machine containing the two original retained runs (each containing summary.json, component_run and runtime_report):

```bash
python scripts/verify_g5_saved_receipt.py --first /private/run_1 --second /private/run_2
python -m pytest -q tests/test_verify_g5_saved_receipt.py
```

The new wrapper delegates byte/provenance checks to the existing strict comparator, rejects aliased paths and shared evidence files, and emits a scoped receipt to stdout. Exit 0 means the stored trees agree and satisfy their recorded attestations; exit 1 means mismatch; exit 2 means missing, malformed or unsafe evidence. It cannot prove independently executed runs from matching files alone, and does not re-open original ZIPs. Do not publish private trees. Actual _009 reattestation remains BLOCKED until those trees are supplied locally.

## New metadata screening (10 December)

Battery A:
- [AITO / Seres, Liu et al. 2026](https://doi.org/10.3390/batteries12070245): 50 faulty and 10 normal vehicles, 142 reported voltage-outlier events, 96 cell-voltage channels, temperature and pack measurements. Article directs inquiries to corresponding author; raw access, repair adjudication, dates, complete v11 input contract and non-overlap are unverified. REQUEST_ACCESS, not admitted.
- [Cell inconsistency, Nature Energy 2026](https://www.nature.com/articles/s41560-026-02131-5): reports 116 cars and 17 buses, 587.5 million processed rows. Relevant measured signals; availability of dated independent physical failure/service records, complete required channels and rights not established in this screen. METADATA_ONLY.
- [Battery Data Commons 515-EV fault dataset](https://batterydatacommons.org/dataset/?category=field&id=bdc_000241): candidate discovery record, likely related to prior public releases; exact identity, overlap, event timing and access must be resolved before any admission. METADATA_ONLY, do not score.

Charging B:
- [Public DC fast charging reliability study](https://doi.org/10.1177/03611981241244798): session end types and station identifiers; raw row-level access, reporting delay, rights and mapping to the exact 30-minute technical termination-code target not confirmed. REQUEST_ACCESS.
- [ACN-Data](https://ev.caltech.edu/dataset): public session times, station IDs and energy; compatible technical termination-code labels not established in documented fields. NOT_ADMITTED for current target.
- [DOE CALSTART charging data](https://livewire.energy.gov/ds/calstart/charging): session dictionaries and vehicle/charger links; verify whether dated technical termination outcomes, reporting clocks and independent site identities exist before use. METADATA_ONLY.

No source bytes downloaded, no license approval inferred, no requests sent, no external labels opened. Candidate source documentation is not model evidence.

## Admission and execution criteria

Battery A: use existing [preflight](G6_EXTERNAL_COHORT_PREFLIGHT.md). Freeze the complete measured channel contract, preprocessing, model, threshold and abstention policy on development only. Require documented dated physical faults, controls, source/EV/pack non-overlap and independent review before holdout access. Evaluate ROC-AUC >=0.75, recall >=0.70, FPR <=0.10 and AP above prevalence per claimed profile; keep abstentions in denominators.

Charging B: predeclare a new network and target dictionary; require station IDs, start/end times, report availability times, all sessions including normal controls, and compatible technical end codes. No features derived from the current session end or outcome at issuance. Split stations and time before fitting, calibrate and choose thresholds on development only, report Brier, AP, AUC, precision, recall, FPR, alert burden and station-wise coverage. Report cold-start separately from causal warm history. Do not map low delivered energy to a technical fault without validated adjudication.

All full scientific acceptance and model promotion flags remain false. Tests for this increment must pass before merging. No claims of fresh execution or independent evaluation.
