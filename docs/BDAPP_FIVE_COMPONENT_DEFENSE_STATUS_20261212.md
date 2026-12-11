# Five-component defense readiness — 12 December 2026 KST

Evidence crosswalk reviewed at main b38afe6d40252e441fe4f7557c17e9ac3093e96e. No new model execution, raw-source replay or independent admission in this increment. Use original [master-plan reconciliation](BDAPP_MASTER_PLAN_RECONCILIATION_20261211.md), [P0–P3 ledger](BDAPP_P0_P3_STATUS_20261211.md), [baseline disposition](BDAPP_BASELINE_DISPOSITION_20261211.md), and [latest defense addendum](BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md) as supporting evidence. The ten research tasks were executed, not all accepted.

| Component | Original A / monitoring | Original B / forecast | Latest auxiliary experiment | Remaining evidence |
|---|---|---|---|---|
| Battery | v14 recall 63.33/62.50/66.67%, below 70% | NASA +1 cycle MAE 0.468695 vs persistence 0.565964 pp; INL capacity MAE 2.304 vs 4.200 Ah on four VINs | [Li V3](BDAPP_P01_LI_V3_ROBUST_CALIBRATION_RESULTS_20261212.md): recall 82.69%, FPR 7.86%, mean within-block AUC 0.9526, 4/5 blocks | Independent dated faults, compatible signals and vehicle identity, NASA publisher archive and CALCE chronology; Li V3 is not the original task |
| Motor | Paderborn vibration bearing-balanced F1 0.747879 | Selected MAE 0.04732460 vs persistence 0.04068955 (log1p RMS); baseline retained | [CORA bridge](BDAPP_P05_CORA_BRIDGE_CLASSIFIER_RESULTS_20261211.md): fusion macro-F1 0.6708, 39 complete records, four frequency folds | Independent traction motor identity, real degradation and warning outcomes |
| Inverter | Conditional Vce gain ~1.9%, below 5% | Persistence MAE 0.1234 V | [CORA DUT](BDAPP_P06_CORA_HELDOUT_DUT_PROTOCOL_20261211.md): Ridge MAE 24.27% worse than persistence, 7566 origins | Whole-EV inverter longitudinal data, compatible Vce and outcome contract |
| Thermal | Conditional estimate gain ~2.1%, below 5% | 30/60/120 s MAE gains 17.2/25.9/34.1% | [McMaster episodes](BDAPP_P07_MCMASTER_EPISODE_RESULTS_20261212.md): 3/3 reference upcrossings with trend and ridge; same laboratory pack | OEM-applicable threshold and independent crossing events; original field test has zero positives |
| Charging | Current forecast gain 1.54%, below 5% | Brier 0.08010 vs 0.09096; same-release 19-post holdout 7.22% skill | [Autosun](BDAPP_P08_AUTOSUN_THRESHOLD_TRANSFER_PROTOCOL_20261212.md): 15 min recall 60.086%, FPR 10.083%, auxiliary binary label | Compatible future technical end code, measured receipt clocks, independent station network |

Do not compare cross-component metrics as one accuracy or average their percentages. Baselines retained where original usefulness thresholds were missed. No new production model hosting approval.

## Academic and engineering state

[RC4 submission index](BDAPP_RC4_SUBMISSION_INDEX_20261212.md) is the currently verified frozen academic candidate (255e71f1c5a6f496adb387e33d8495c25c266bb7). RC4 CI: 1279 passed on each Python 3.11 and 3.12, zero pytest warnings. This is one suite tested twice, not 2558 unique tests. Candidate source-kit replay 137.44 s parent wall time; not an exact RC4 end-to-end execution. Historical 92.58 s exact-checkout and 164.24 s published slide runs remain revision-specific. Public Render demo is a separate mutable deployment. No new public smoke in this increment.

PR #281 merged with updated Li V3 defense Q&A; #282 merged with verified RC4 index. RC4's frozen PPTX and Q&A blob are unchanged; latest Q&A on main is a separate addendum. Keep original presentation metrics intact.

## Next gates

1. Confirm fresh public demo/version and browser checks, clearly scope live-session tests.
2. Verify latest documentation links and evidence consistency; do not silently replace frozen RC4 artifacts.
3. Student rehearsal, actual midterm feedback, contribution verification and instructor submission requirements.
4. Independent owner data acquisition (#175 and other external source gates), not more test-driven selection on exposed cohorts.
5. Legacy _009 reattestation only when retained trees become available.

P0.1 PARTIAL, P0.2 NOT_ACCEPTED; P0.5/P0.6 WAITING_ACCESS. Full G5/G6, field and production acceptance remain open.
