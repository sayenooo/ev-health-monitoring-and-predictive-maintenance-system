# HealthCar BDAPP defense

The 10-slide deck is synchronized with the 10 December evidence cutoff. Rehearsal includes a 90-second offline demo. The course rubric and total speaking time are unconfirmed.

| Slide | Speaking cue |
|---|---|
| 1 · HealthCar | We built a research prototype to monitor and forecast component-specific quantities across five EV domains. |
| 2 · Research problem | Introduce monitoring A and prediction B. Give an example of each before showing the ten branches. |
| 3 · Data and evaluation | Explain why battery cells, bearings, IGBTs, road vehicles and charging stations retain separate identities, clocks and holdouts. |
| 4 · Implementation | Follow the pinned archives through source adapters, 18 inference streams, separate NASA and Charging companions, the verified report and the browser dashboard. |
| 5 · Monitoring | BMW electrical Ridge beats the candidate on voltage error. For Motor A, distinguish the fixed fusion input contract from the vibration view's higher laboratory F1. Three other branches fell below their improvement gates. |
| 6 · Prediction | Lead with Thermal MAE reductions of 17.2%, 25.9% and 34.1%. INL covered four VINs. Charging B predicted a technical end code at session start. Motor B retained persistence. |
| 7 · Battery v14 | Final calibration was isolated from model selection. Recall was 63.33%, 62.50% and 66.67% at FPR below 10% on previously studied EVs. All missed the 70% recall gate. |
| 8 · Demo | Open the downloaded dashboard and follow the rehearsal script below. |
| 9 · Verification | The 9 December Linux replay took 96.83 seconds and matched 18 source hashes, two NASA tables and 560,329 Charging outputs. The 10 December audit independently reproduced 67 historical tuning decisions. The replay time is an offline workload measurement. |
| 10 · Conclusion | Ten research branches were executed. Engineering acceptance covers the declared Linux archive scenario. Independent EV validation, field warning calibration and full global acceptance remain open. |

## 90-second offline demo

Before presenting, download [the standalone dashboard](../demo/bdapp/index.html), open it locally in a browser and leave it at the top of the page. Keep slide 8 as the fallback if switching windows fails.

| Time | Action | Suggested narration |
|---|---|---|
| 0–20 s | Scroll to **Verified archive replay**. | “The verified archive contains 10,957 results from 18 streams. There are 228 unavailable results with explicit reasons, 80 review flags and four notifications.” |
| 20–43 s | Filter **Thermal → Prediction** in the component section. | “On four CUPRA Born vehicles, the 120-second coolant temperature forecast reduced MAE by 34.1% versus persistence. This target is coolant temperature.” |
| 43–65 s | Reset filters and show the first two BMW voltage examples under model outputs. | “Here the first window is unavailable during warm-up. The next output shows the estimate, source clock and model version.” |
| 65–80 s | Open the warnings section and advance through the first steps. | “This synthetic sequence illustrates the interface’s warning transitions. The archive counts above come from the recorded results.” |
| 80–90 s | Return to the slide deck. | “The Linux replay matched the archived hashes. Independent field validation remains open.” |

[Academic report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md) · [Replay receipt](../reports/g5_uninterrupted_pinned_runtime_20261209/README.md) · [v14 CI receipt](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48498270802/artifacts/16378890800)
