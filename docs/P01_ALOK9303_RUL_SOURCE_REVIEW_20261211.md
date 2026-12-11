# P0.1 / P0.2 — Alok9303 Battery RUL repository review

Reviewed 11 December 2026, source: https://github.com/Alok9303/ai-powered-intelligent-battery-management-and-health-monitoring-for-evs-python. Read-only static review plus full CSV arithmetic inspection; no external application executed, no serialized model loaded, no third-party code or data copied into HealthCar.

## Executed evidence

- Battery_RUL.csv Git blob `4d7050ab89c3a6406fef0fc2b990b14c88ae1f99`, 1,142,928 bytes per source inventory. All 15,064 rows read; nine numeric columns, no nonfinite values detected by the numeric inspection. Fields: cycle index, discharge duration, voltage decrement duration, maximum discharge voltage, minimum charge voltage, time at 4.15 V, constant-current duration, charging duration, RUL.
- 14 contiguous sequences ending at RUL zero, no unassigned rows, strictly increasing cycle index within each inferred sequence. Every sequence begins at cycle 1; last indices range 1103–1134. All 15,064/15,064 rows satisfy RUL = sequence's final cycle index minus current cycle index. This is an inferred sequence grouping using the outcome, not a verified physical battery ID or a causal predictor. Zero RUL is not an independently adjudicated physical fault.
- Published secondary literature describes the matching nine-column, 15,064-row Battery RUL summary as derived from 14 HNEI laboratory NMC-LCO 18650 cells (nominal 2.8 Ah). See https://pmc.ncbi.nlm.nih.gov/articles/PMC11700096/ and https://www.sciencedirect.com/science/article/pii/S2590174526003636. Primary source directory https://www.batteryarchive.org/list.html. Strong schema and row-pattern match, not an authenticated raw-cell crosswalk or exact publisher-byte match. Actual end-of-life criterion in the original experiment not established by the reviewed CSV.
- No EV/pack IDs, dated fault/repair confirmation, controls, SOC, current/temperature traces or complete 128x8 frozen Battery A contract. No LICENSE file in inspected root inventory despite MIT assertion in README; dataset-use permissions and original lineage require independent verification.

## Model and evaluation review

- `hatti.py` blob `e43b926a0fdaf2b61dcfffb3aed48c44e5682727`: ExtraTrees, RandomForest, XGBoost regressors; target-correlated feature selection and outlier filtering on complete data before random row split. No physical-group or forward-time split. Test exposure during preprocessing and potential same-cell train/test contamination. R2/RMSE are regression metrics, not Battery A recall, FPR or ROC-AUC.
- `nn.py` blob `0438f6b33319d9fe85f8f52e90e70dfab7427b32`: same full-data preprocessing and random row split; test subset used as training validation. No separately isolated calibration or final test.
- `app.py` blob `e5c3f71aafe4b53c191c6d8b9fc081358e797b05`: Flask/Keras inference, visualizations, generative explanations. Static review found embedded credential-like literals; do not execute or reproduce them. Generated text is not independently validated diagnosis.

## Decision

NOT_ADMITTED for P0.1/P0.2. Candidate only for a separately declared laboratory Battery B RUL investigation if original cell identities, cycle/endpoint semantics, data-use rights and independent group splits are established. A completed-cycle feature is not available before that cycle finishes. Do not use final cycle count as an input. No need to train or score this table under the present Battery A protocol. Frozen HealthCar metrics unchanged, no new scientific PASS. P0.1 PARTIAL, P0.2 NOT_ACCEPTED.
