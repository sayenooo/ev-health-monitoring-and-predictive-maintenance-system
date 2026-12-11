# HealthCar — guided defense demo

[Open the public cockpit](https://healthcar-telemetry.onrender.com/cockpit) · [Offline RC4 kit and access instructions](../reports/defense_offline_kit_receipt_20261212.md) · [Full defense runbook](../docs/BDAPP_DEFENSE_DAY_RUNBOOK_20261212.md)

## Before presenting

Open the cockpit in a fresh browser window. Try **Guided demo** once, finish it and confirm the cockpit returns to **No measurements**. Keep the offline dashboard open in a second window. Use the [local web quickstart](README.md) if you want to rehearse against a local server.

## Slide 9 · 60-second walkthrough

| Elapsed | Action | Spoken cue |
| --- | --- | --- |
| 0–20 s | Select **Guided demo** and point to the source label. | “The cockpit uses explicitly simulated measurements. The dashboard processes this sample and keeps its source visible.” |
| 20–40 s | Use **Next** to move through Thermal, System Check and the timeline. | “The thermal view shows the measured channel, its configured review limit and the observed deviation over time.” |
| 40–60 s | Show prediction and maintenance, then select **Finish**. | “The prediction view points to its own research dataset. This preview creates no saved maintenance records.” |

If the demo stays on **Preparing** for about five seconds during the presentation, switch to the pre-opened offline dashboard. Select **Thermal → Prediction**, show the 120-second baseline comparison, then show an archived result or an unavailable state. The offline dashboard displays retained research evidence and marks its illustrative warnings.

[Earlier 100-second workflow demo](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/21065535cbcaf574f21614fc3d8b0d4e352a4f34/product/DEFENSE_DEMO.md) · [Public browser verification scope](../reports/defense_public_recheck_20261212.md)
