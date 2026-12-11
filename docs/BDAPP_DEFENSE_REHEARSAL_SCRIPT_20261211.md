# HealthCar — ten-minute defense rehearsal script

**Draft for the student, not a rehearsal receipt.** Based on the published [ten-slide deck](HealthCar_BDAPP_Defense_Final_20261211.pptx) and its [alignment receipt](../reports/p15_final_defense_alignment_20261211.json). The planned 600 seconds include the demo; whether questions are included must be confirmed. Speak in your own words. Only the organization of project work is student-confirmed; verify any other personal contribution before adding it.

## Slide 1 — HealthCar (00:00–00:25)

Good morning. Today I will present HealthCar, an EV health monitoring and predictive maintenance research prototype. It connects five component domains: battery, motor, inverter, thermal management and charging. My research question is how to make heterogeneous component-level evidence usable in one reproducible system, without treating different datasets as measurements of the same car.

## Slide 2 — Background and motivation (00:25–01:10)

Electric vehicles have multiple interacting systems, but the available research datasets describe very different sensors, operating conditions and outcomes. A battery capacity forecast is not the same task as motor fault classification or charging-session risk prediction. Combining these results into a single health score without validation would be misleading. HealthCar therefore uses a component-specific approach. The goal is to compare models against transparent baselines and present the results in a common interface that also explains uncertainty, missing measurements and limitations.

## Slide 3 — Objectives and individual contribution (01:10–01:55)

The project has two research tracks for each component: A, health monitoring, and B, predictive maintenance. Together, they form ten studies. The objectives are to establish source-specific evaluation protocols, compare candidate methods with baselines, and integrate their outputs into a reproducible pipeline with an evidence dashboard. My confirmed individual contribution is organizing the project work. This involved coordinating the structure of the work; I will explain any further contribution only where I can substantiate it. The important point is that implementation and scientific acceptance are evaluated separately.

## Slide 4 — Literature survey (01:55–02:40)

I used a PRISMA-style rapid evidence map rather than claiming an exhaustive systematic review. The initial search captured forty records, of which twenty-five were screened and seventeen retained for descriptive mapping. A separate Crossref search captured seventy-five occurrences. Across both pools, there were one hundred fifteen captured occurrences, ninety-eight working records and twenty-three descriptive retentions. Fifteen article texts were inspected in part, while fourteen records remained unresolved. The review informed dataset selection and task definitions, but it does not establish that HealthCar is the first integrated system.

## Slide 5 — Methodology and architecture (02:40–03:55)

The architecture starts with five pinned research archives and source-specific adapters. These adapters preserve source identity, measurement units, timestamps and availability. After quality checks, each task applies its own model and baseline. Depending on the study, the evaluation uses group-based or temporal separation, and the training, calibration and evaluation stages remain distinct. The common result contract records the component, task, source, estimate, interval where available, and the original review decision. The next layer is an isolated monitoring journal. It retains events and supports reproducible replay without merging unrelated assets into a fictional vehicle. NASA forecasts and the large charging outputs are reproduced through separate companion workflows. Finally, the research dashboard presents archived results, while the web application supports synthetic or user-provided measurements. A missing channel remains unavailable, rather than being replaced with an invented prediction. This design separates model evaluation, engineering reproducibility and operational usability.

## Slide 6 — Implementation and experiments (03:55–04:55)

For implementation, I used datasets including BMW, NASA and CALCE battery studies, INL, the NC2023 battery fault source, Paderborn and PRONOSTIA, IGBT experiments, TUM and charging records. These sources have different physical units and observation structures, so evaluation is defined separately for each task. Group splits reduce the risk of leakage between related measurements; temporal splits preserve the order needed for forecasting. The repository also contains source preparation and feature-lineage audits. Sixty-seven historical selection decisions were reviewed and all ten headline comparisons were reconciled. However, reconstructing a previous experiment is not a new independent test. We retain negative results instead of choosing only the successful models.

## Slide 7 — Monitoring results (04:55–05:55)

The monitoring results are mixed. The BMW voltage monitoring comparison has mean absolute errors of 1.420 and 1.143 volts, so the candidate does not improve on its baseline. For the Paderborn motor study, vibration classification achieved an F1 score of about 0.748, while the regime-holdout result was 0.647. The decline shows why evaluation under different operating conditions matters. Inverter, thermal and charging monitoring did not meet the required five-percent improvement criterion. The battery fault candidate also falls below the seventy-percent recall gate. These are important findings: the framework makes it possible to identify which models should not be promoted, rather than interpreting every trained model as a successful maintenance solution.

## Slide 8 — Predictive results and discussion (05:55–07:10)

For predictive maintenance, thermal forecasting showed mean absolute error reductions of 17.2, 25.9 and 34.1 percent at the studied horizons. At the longest horizon, only about 56.2 percent of the potential complete-origin pairs were evaluable, so this result must be read together with coverage. The INL capacity comparison produced 2.304 versus 4.200 amp-hours on four vehicle identifiers. This is a small scoped comparison. Charging B achieved a Brier score of 0.08010 versus 0.09096 at session start, where a lower Brier score is better. A retrospective nineteen-post holdout showed 7.22 percent skill, but those posts came from the same previously exposed source. It does not establish independent-network generalization. The motor prediction comparison was negative, and NASA performance must be compared with both persistence and drift. These results demonstrate that the best approach depends on the target and the evaluation protocol.

## Slide 9 — System verification and demonstration (07:10–08:50)

The slide records five original archives, eighteen verified streams and twenty-two journals. The revision-attested run finished in 164.24 seconds with exit code zero. Later runs have different timing scopes. Now I will demonstrate the public research interface using synthetic measurements.

**Demo cues — within these 100 seconds, not extra time:**

Estimated opening: 40 words in 25 seconds (approximately 96 words/minute). Allow transitions and pauses for numeric results. The written script is not a measured rehearsal; use a stopwatch and keep 5–10 seconds of contingency by shortening optional explanations if needed.

- 07:35–07:55: open [public cockpit](https://healthcar-telemetry.onrender.com/cockpit) in a fresh browser context; click Guided demo. Explain synthetic measurements, not a physical EV.
- 07:55–08:15: advance through thermal inspection, five-system check and retained simulated deviation. Point to the configured limit and source label.
- 08:15–08:35: advance to research predictions and maintenance guidance; explain that NASA laboratory predictions are not predictions of the illustrative car. Finish demo.
- 08:35–08:50: point to the archived receipt or show slide 9 again. Mention public HTTP and two-viewport guided browser acceptance, separate from archived replay.

If the network fails, stay on slide 9 and explain the same flow with the [offline research dashboard](../demo/bdapp/index.html) already prepared on your own computer. Do not claim a live demo took place if it did not.

## Slide 10 — Conclusion and future work (08:50–10:00)

To conclude, HealthCar integrates ten component-level studies, transparent baseline comparisons and a reproducible evidence pipeline into a single research prototype. The engineering results show that we can replay source-separated outputs and expose them in a working interface. However, the full scientific acceptance gate is still open. For Battery A, the frozen candidate achieved recall values of 63.33, 62.50 and 66.67 percent, below the seventy-percent target. The independent passenger-EV sources we screened do not yet provide verified physical nonoverlap, compatible inputs and dated fault and control outcomes together. Charging B also needs a validated measured-prefix model and independent network testing. The original TUM inverter-coolant reference-crossing experiment has no positive complete test origins; later McMaster battery-pack results are separate auxiliary evidence, not an OEM threshold validation. Future work is to obtain those sources, freeze the evaluation protocol before scoring, and verify performance on physical vehicles. The main contribution is a transparent and reproducible research system that reports both successes and failures. Thank you.

## Likely Q&A — not actual midterm feedback

| Question | Suggested answer |
|---|---|
| Is this one connected physical EV? | No. Five source domains are integrated through a common contract, not synchronized observations of one vehicle. |
| Why not use one overall accuracy? | Tasks use different targets, units, baselines and metrics. Aggregating them into a single accuracy would be invalid. |
| Did Battery A achieve its target? | No. All three frozen v14 recalls are below 70%; no independent cohort has been admitted. |
| Is the product ready for physical fault diagnosis? | No. It is a scoped research prototype. User-limit review is not a certified diagnostic decision. |
| How is leakage controlled? | Use task-specific group or temporal separation and separate tuning/calibration/test stages. Physical identity and historical feature provenance still have documented limits. |
| Is Charging B an in-session prediction? | The accepted comparison is at session start and concerns technical termination codes. An auxiliary Autosun prefix-label model was evaluated later, but the original measured-prefix technical-termination model and independent network evaluation are open. |
| Why show the older 164.24-second run? | It is the exact published slide snapshot. Later 92.58-second exact-checkout and 102.44-second source-kit computational runs are separate revisions and timing scopes. |
| Is the public site using all original models? | No. Some models support scoped historical inference; restricted Thermal/Charging models remain archive-only publicly. |
| What did you personally contribute? | Organization of the project work is confirmed. Explain specific additional activities only if you can demonstrate your own understanding and work. |
| What was the midterm feedback? | Retrieve the actual questions and answer them. Do not substitute this practice Q&A for documented feedback. |

## Rehearsal record — fill after an actual run

- [ ] Presenter details verified; exact midterm questions reviewed.
- [ ] Practice with a timer; actual duration: ___.
- [ ] Public demo executed in a fresh context; fallback tested.
- [ ] Explain negative results and distinguish archived, synthetic and physical data.
- [ ] Verify personal contribution statement.
- [ ] Confirm submission and Q&A timing with instructor.

No completed rehearsal or instructor approval is asserted.

For optional later-research Q&A, see the [12 December evidence addendum](BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md). This does not extend the planned presentation or replace frozen slide results.
