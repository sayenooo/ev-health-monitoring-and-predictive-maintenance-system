# HealthCar final defense synchronization — 11 December 2026

Local editable PPTX: HealthCar_BDAPP_Defense_Synchronized_20261211.pptx. Source candidate SHA-256 7f624459c69f3a735f042da613e396f23ac38be3c84325f736415724b6ca159e; output SHA-256 c2614cef1cbeb13b8abe148fb0178868ebd032af93cce0c928cb4d05d1c6158c; 67,590 bytes. CRC PASS; 10 slides, all rendered; overflow test PASS; 15 text shapes modified, notes updated on 5/7/8/9/10. Layout and timing preserved (25+45+45+45+75+60+60+75+100+70=600 seconds). Actual binary delivered separately in chat; not uploaded to repository by this commit. Historic binary remains.

| Slide | Evidence |
|---|---|
| 5 | Original archive replay, clean revision; no new live inference |
| 7 | Frozen Battery v14 replay 347 exposed EVs; recall 63.33/62.50/66.67%, all below 70%; no promotion |
| 8 | Thermal 17.2/25.9/34.1% MAE reduction; INL 2.304 vs 4.200 Ah on four VINs, 45.15% gain; Charging B session-start Brier 0.08010 vs 0.09096, same-source 19-post holdout 7.22% skill |
| 9 | cb3429b clean revision-attested run, 106.50 s, exit 0, 18 streams, 22 journals, five SHA-verified original archives, 7,136 NASA policy rows, 560,329 Charging results |
| 10 | Independent diagnosed EV cohort, recall target, traction/inverter/charging field evidence, measured charging prefixes and warning calibration remain open |

Sources: [P1.2 attested report](../reports/p12_cb3429b_attested_full_20261211.md); [headline metric audit](../reports/p15_primary_metric_crosscheck_20261211.md); [v14 replay](../reports/p15_v14_prediction_replay_20261211.json); [INL reconstruction](../reports/p15_inl_prediction_reconstruction_20261211.json); [candidate record](BDAPP_DEFENSE_CANDIDATE_20261211.md). Full G5/G6 and independent validation remain false. Prior PPTX version is historical. P1.5, P2.4 and P2.5 remain partial pending publication and final CI/approval. No unsupported student authorship or fabricated midterm questions.
