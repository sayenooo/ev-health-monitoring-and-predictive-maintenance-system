# HealthCar — guided BDAPP defense demo

**Current public product (12 December 2026)** · [HealthCar 3.0 Cockpit](https://healthcar-iot-cockpit.onrender.com/v3/) · [ML workspace](https://healthcar-studio.onrender.com/ml) · [Model Center](https://healthcar-studio.onrender.com/models) · [Battery inference](https://healthcar-studio.onrender.com/driver)

The public cockpit belongs to the companion [HealthCar-IOT repository](https://github.com/sayenooo/HealthCar-IOT). The BDAPP model workspace remains a separate hosted application. Links connect the experiences; synthetic vehicle readings are not inputs to the original historical research models.

## Before presenting

Open the Cockpit, ML workspace and Driver Mode in separate browser tabs. On Driver Mode, locate **From data to prediction** and run the NASA historical example once. Check that a result is returned, then rehearse the tab switch. Keep the [verified extracted RC4 offline kit](../reports/defense_extracted_kit_acceptance_20261212.md) open separately. Free hosting may need to wake up. Never upload personal telemetry.

## Slide 9 · 60-second public walkthrough

| Elapsed | Action | Spoken cue |
| --- | --- | --- |
| 0–15 s | Show Vehicle Overview and Digital Twin; point to the source label. | “This public cockpit shows synthetic telemetry for five EV systems, not a connected vehicle.” |
| 15–40 s | Switch to [Driver Mode](https://healthcar-studio.onrender.com/driver), choose 5 or 10 cycles and run the historical Battery prediction. | “This separate experiment uses a held-out NASA laboratory cell. The Ridge model estimates future state of health from past capacity features, not simulated pack voltage.” |
| 40–60 s | Compare Ridge and persistence MAE, then show the [Model Center](https://healthcar-studio.onrender.com/models) or [research library](https://healthcar-iot-cockpit.onrender.com/v3/#research). | “We evaluate models against baselines and retain source-specific limitations. Archived-only results are distinguished from executable inference.” |

If an endpoint is slow, fails validation or returns unavailable, do not invent a prediction. Use the pre-opened offline dashboard instead: select Thermal → Prediction, show the 120-second baseline comparison, then an archived result or unavailable state. The offline viewer is not a live inference service.

## Scope and versioning

- Public cockpit: [IoT deployment branch](https://github.com/sayenooo/HealthCar-IOT/tree/release/public-cockpit).
- BDAPP workspace: [deployment branch](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/tree/release/healthcar-studio-20261212).
- [Frozen RC4 academic submission](../docs/BDAPP_RC4_SUBMISSION_INDEX_20261212.md) remains unchanged; its historical timing and results must not be relabeled as measurements of the new website.
- The former guided tour remains documented in the [previous revision](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/cec4a047498f12e313551b17d12bb1409c83d148/product/DEFENSE_DEMO.md). [Earlier public browser evidence](../reports/defense_public_recheck_20261212.md) applies to that release, not the new cockpit.
- This is a rehearsal plan, not a claim of a completed new browser test or physical-EV validation.
