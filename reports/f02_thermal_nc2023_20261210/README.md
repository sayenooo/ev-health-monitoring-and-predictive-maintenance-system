# F02 — Thermal primary-source reconstruction and NC2023 exposure review (10 December 2026)

Base main 53b74b3cfb10d893687b80d4165813c9a2a7031c; PR #76 merged after research CI 48445426211 passed. Audited the exact original Thermal ZIP and actual NC2023 role CSVs on this revision. No model fitting, threshold changes or new blind cohort.

## Thermal actual execution
All four embedded primary TUM Parquet files matched the SHA-256 pins in the source manifest. Used the existing bounded Thrift/Snappy decoders for exact approved bytes because PyArrow is unavailable. Reconstructed 10-second grid using backward-only as-of joins, source-range/conflicting-timestamp invalidation, per-signal TTL and session-boundary isolation. This reconstructs the original processing rules; it does not independently validate sensor hardware or source clock accuracy.

| Vehicle | Raw rows | Selected signal rows | Grid rows | Sessions | Complete five-signal rows |
|---|---:|---:|---:|---:|---:|
| CUP2 | 3743488 | 1136931 | 27109 | 463 | 16614 |
| CUP3 | 986864 | 314999 | 6958 | 158 | 4573 |
| CUP4 | 4943471 | 1570515 | 34934 | 636 | 23797 |
| CUP5 | 3305981 | 1145117 | 21578 | 426 | 17638 |
| Total | 12979804 | 4167562 | 90579 | 1683 | 62622 |

All 15 value/age/source-time columns matched at each grid identity (numeric absolute tolerance 1e-9, NaN masks equal, exact parsed source clocks). Rebuilt features with four consecutive valid temperature observations; 54,394 complete issue-time origins. Reconstructed eligibility, target clock and same-session full future temperature availability for 51,709/46,704/40,227/30,568 origins at 10/30/60/120 seconds. All 169,208 origin/horizon keys matched the earlier issued-at evaluation export. This is eligibility/clock verification, not a comparison of every stored numerical label or a new training execution. The offline metrics are conditional on future target availability; 48,368 of the 217,576 complete-origin/horizon combinations cannot be evaluated under the original full-span rule. The actual ThermalRuntime.step computes forecasts from current features without consulting future target availability; do not confuse the retained evaluation export with that runtime. Quantify forecast issuance versus evaluable outcome coverage separately in final acceptance. The two executed scripts match Git blobs eb5772b4ea0863ab420d184537d53d52045b1bc7 and 7af365baf131906559a4a790b808f990ab82c1de.

## NC2023 exposure and nested roles
Directly audited complete CSV text from the repository for v7, v8, v10, v11. v7/v8/v11 each have 5,899 role rows, 15 outer and 45 inner partitions; v10 has 1,735 rows and 15 outer partitions. Each outer partition covers its entire brand cohort without duplicated keys, each outer development test covers the cohort once across folds, and each inner role inventory excludes the outer test. Labels match registry where present (v7/v8 omit labels); v11 response_fit flags only normal fit vehicles. Brand-scoped IDs are not proof of physical identity across distinct datasets.

| Brand | Disclosed IDs | Positive | Fresh eligible |
|---|---:|---:|---:|
| 1 | 198 | 30 | 0 |
| 2 | 49 | 16 | 0 |
| 3 | 100 | 9 | 0 |

Historical Brand3 external partition (35 calibration, 65 external test) is now entirely exposed. Do not call its 65 test vehicles a fresh independent final cohort.

**New scientific finding:** v7/v8/v11 choose the final outer calibration partition from the development pool *after* inner model selection. Every final outer calibration member was previously an inner validation member. For each of these three protocols:

| Brand | Outer calibration fold-member instances | Reused in inner validation | All inner role instances of these members |
|---|---:|---:|---:|
| 1 | 237 | 237 | 711 |
| 2 | 50 | 50 | 150 |
| 3 | 130 | 130 | 390 |
| Total | 417 | 417 | 1251 |

These are fold-member instances, not unique vehicles. This does not show outer-test leakage, but the final calibration sample is not untouched by model selection. Therefore the calibration independence claim must be qualified. Inspect actual code (feature_augmentation_v11.py and develop_profiles_v7.py) and role manifests. A prospective protocol must reserve final normal-only calibration EVs before any inner selection; then inner training/validation use only remaining development EVs. Do not retune the exposed outer test or promote a model based on this audit. Raw feature-extraction lineage and cross-source physical independence are not established here.

## Reproduction and limitations
```bash
python scripts/audit_thermal_raw.py "<original Thermal ZIP>" CUP2 --output cup2.json
# Repeat for CUP3, CUP4, CUP5
python scripts/audit_thermal_targets.py "<original Thermal ZIP>" --output targets.json
python scripts/audit_nc2023_exposure.py --output nc2023.json
python -m pytest -q tests/test_thermal_nc2023_provenance.py
```
The Thermal scripts were actually executed locally; a synthetic backward-only TTL test also passed. NC2023 counts were computed directly on full GitHub CSVs using an equivalent JavaScript audit; the portable Python implementation and its repository-manifest test await hosted CI. No full model refit or new independent testing. F02 remains partial for Charging A upstream interpolation, raw NASA/CALCE and Motor/IGBT extraction provenance, NC2023 raw preprocessing and genuinely new physical EV identity. F03 must address the calibration split design before any new selection study; preserve historical results and existing deployment flags.
