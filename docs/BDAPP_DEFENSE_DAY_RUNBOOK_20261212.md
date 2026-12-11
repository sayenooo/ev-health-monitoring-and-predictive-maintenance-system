# HealthCar — defense-day runbook (practice, not a completed rehearsal)

Defense 17 December 2026. Ten slides, 600 seconds planned including the demo; instructor timing and submission requirements still to be confirmed. Use the [RC4 pinned deck and index](BDAPP_RC4_SUBMISSION_INDEX_20261212.md), [English rehearsal script](BDAPP_DEFENSE_REHEARSAL_SCRIPT_20261211.md), and [latest Q&A](BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md). No changes to the deck, scientific metrics or acceptance gates.

## Before entering the room

- Download the PPTX and the standalone [offline dashboard HTML](https://raw.githubusercontent.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/255e71f1c5a6f496adb387e33d8495c25c266bb7/demo/bdapp/index.html). Save the latter as index.html; open it in a browser and verify the bundled views without internet. If local links to other files are required, retain the corresponding repository tree. The journal viewer is optional and needs its own HTML and real receipt.
- Open the public cockpit https://healthcar-telemetry.onrender.com/cockpit in a fresh browser window. Test once before presenting, finish the demo, verify "No measurements." Do not connect an actual car or import personal telemetry.
- Have the offline dashboard and deck open locally; test projector scaling, screen switching, and stopwatch.
- Confirm actual midterm questions and personal work; do not substitute suggested Q&A for evidence. Organization of project work is the only confirmed individual contribution so far.

## Presentation clock

| Time | Slide / action | Key cue |
|---|---|---|
| 0:00–0:25 | 1 Title | Research prototype, five domains |
| 0:25–1:10 | 2 Motivation | Different outcomes cannot be one accuracy |
| 1:10–1:55 | 3 Objectives | Ten A/B tasks, verified contribution |
| 1:55–2:40 | 4 Literature | Rapid evidence map, not exhaustive PRISMA review |
| 2:40–3:55 | 5 Architecture | Source adapters, models, result contract, journals |
| 3:55–4:55 | 6 Data/experiments | Group/time split, source boundaries |
| 4:55–5:55 | 7 Monitoring | Motor F1; failed battery recall and utility gates |
| 5:55–7:10 | 8 Prediction | Thermal, INL, charging comparisons; limits |
| 7:10–8:50 | 9 Verification + demo | Historical replay 164.24 s, then synthetic tour |
| 8:50–10:00 | 10 Conclusion | Reproducible integration; independent testing still open |

## Slide 9: live demonstration and bounded fallback

| Clock | Interaction | Spoken cue (English) |
|---|---|---|
| 7:10–7:35 | Show slide 9 | "The archived verification reproduced eighteen source streams and twenty-two histories. This next demonstration uses illustrative simulated measurements." |
| 7:35–7:55 | Open cockpit; Guided demo | "The data source is explicitly labeled. This is not a connected vehicle." |
| 7:55–8:15 | Next: thermal, system check, timeline | "We inspect the component, the configured limit and the retained deviation." |
| 8:15–8:35 | Next: prediction, maintenance; Finish | "The research prediction comes from its own dataset; the simulated car does not receive a certified diagnosis. No maintenance records are saved." |
| 8:35–8:50 | Return to slide | "The public interface and archived replay are separate verified workflows." |

If the demo remains preparing for about five seconds during the presentation, use the remaining time on the pre-opened offline dashboard instead of repeatedly clicking. This is a presentation time budget, not a server SLA. Offline fallback: select Thermal / Prediction, show 120-second comparison (34.1% gain with coverage limitation), select archived output / unavailable state, show explicitly synthetic warning example, return to slide. Say "I am showing the offline research evidence viewer because the public connection is slow." If even that is unavailable, stay on slide 9 and describe the pipeline. Do not claim a live interaction occurred. The [public browser recheck](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48833687669) passed all six steps at both viewport widths; earlier [timeout](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48833141877) is retained, root cause unconfirmed.

## Challenge questions — concise practice answers

**Why is this big data?** The project handles heterogeneous time series and large archived populations through source-specific preparation and reproducible result contracts. It does not claim distributed real-time scalability or sum incompatible populations as one sample.

**What is novel?** A task-aware, baseline-aware, traceable integration of five component research domains with explicit missing-data and source boundaries. Not a claim of the first EV monitoring system.

**Does your battery achieve 82.69% recall?** Only the separate Li V3 exploratory snapshot policy. Original Battery A v14 is below 70% in all three development profiles. Li V3 has no verified vehicle identity or event chronology; one of five blocks exceeds the FPR limit.

**Why keep negative results?** A more complex model is not useful simply because it is trained. The original 5% utility gate was preserved; reference baselines are retained when gains are insufficient.

**Is this ready for real cars?** No. The public product supports scoped historical inference, archived evidence and illustrative telemetry; physical validation and restricted model hosting remain open.

## Student rehearsal record (fill only after doing it)

| Item | Actual observation |
|---|---|
| Full duration | ___ |
| Demo duration | ___ |
| Public startup | ___ |
| Offline fallback opened with network disconnected | ___ |
| Actual midterm feedback addressed | ___ |
| Verified personal contributions | ___ |
| Instructor submission requirements | ___ |

This runbook is preparation only. No student rehearsal, new browser execution, instructor approval or scientific acceptance is claimed.
