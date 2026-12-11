# Motor research follow-up

The P0.5 field-data gate remains **WAITING_ACCESS**. The most promising source screened in [PR #286](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/286) is a production-line collection of 1,000 NEV traction motors. Owner-authorized access and independent physical-unit and outcome verification remain pending.

| Evidence | Result and next dependency |
| --- | --- |
| [PMSM source screen and acquisition](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/ef03003d3ec2ff4f613ea85cef8a9f31d87af435/docs/BDAPP_P05_PMSM_EXTERNAL_SOURCE_SCREEN_20261212.md) | The alternate Zenodo bench source yielded six publisher-matched records from one motor. KAIST returned HTTP 403 for its bounded archive inspection. The available result establishes a transport failure during that check. |
| [Held-load classification](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/ef03003d3ec2ff4f613ea85cef8a9f31d87af435/docs/BDAPP_P05_PMSM_LOAD_HELDOUT_RESULTS_20261212.md) | The single-imbalance score reached 72.22% recall and 22.22% false-positive rate across held loads. All six recordings come from the same laboratory motor. |
| [Condition-aware comparison](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/ef03003d3ec2ff4f613ea85cef8a9f31d87af435/docs/BDAPP_P05_PMSM_CONDITION_AWARE_RESULTS_20261212.md) | None of the pooled exploratory variants met all three illustrative targets. Retain the comparison and use disjoint physical motors for a future transfer evaluation. |

The [Lenze-MB source-contract review](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/268f98335365812ebf83682546cf46b0bcc46b56/docs/BDAPP_MOTOR_EOL_SOURCE_SCREEN_20261211.md) found no directly measured vibration channel. Its 16 kHz acquisition cannot reproduce the frozen Motor A 5–20 kHz band.

Use the [current Motor methods and baselines](../components/motor/README.md) for the archived HealthCar scenario.


## Reproduce the exploratory scores offline

Run from the repository root with the research dependencies installed. Both scripts read the included feature aggregate from six recordings on one bench motor. The original runs used NumPy 2.3.5 and scikit-learn 1.8.0. No network or original signal download is needed for this replay.

```bash
python scripts/audit_p05_pmsm_load_heldout.py reports/p05_pmsm_speed_stratified_20261212.json pmsm-load-held-out.json
python scripts/audit_p05_pmsm_condition_aware.py reports/p05_pmsm_speed_stratified_20261212.json pmsm-condition-aware.json
```

The aggregate and both scripts retain the original [PR #286 commit](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/tree/ef03003d3ec2ff4f613ea85cef8a9f31d87af435) bytes. Measurements ultimately come from the [Zenodo PMSM dataset](https://zenodo.org/records/13889418), which the publisher lists under CC BY 4.0. The source branch preserves the acquisition and full-record expansion experiments. These offline comparisons leave model selection and P0.5 acceptance unchanged.
