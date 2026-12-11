# HealthCar product workspace v0.1

## Current product release candidate — 11 December 2026

**HealthCar v3.9.0 · [Public web application](https://healthcar-telemetry.onrender.com/) · [Release candidate and verification ledger](RELEASE_CANDIDATE_20261211.md)**

The product branch exposes a real HTTP research workspace with five-component model evidence, conceptual EV cockpit, temporary telemetry sessions, local garage, saved reports, review tasks and report comparison. The final scoped regression records 59/59 checks on synthetic local workflows. Render confirmed LIVE for the reviewed revision; public API response smoke and current browser E2E remain open. Private Thermal/Charging models are not publicly deployed. No physical fault diagnosis, independent field validation or full scientific acceptance is claimed. Older product versions below are historical checkpoints, not current acceptance.


Real HTTP service, CSV upload and server-side analysis. This is an operational research workspace, not trained-model inference or physical diagnosis. Five optional measurement channels: battery_v (V), motor_vibration_rms (m/s²), inverter_temp_c (°C), coolant_temp_c (°C), charging_kw (kW), and required t_s (elapsed seconds). Numeric envelopes are input sanity checks, not vehicle safety limits. All thresholds are user-configured. Empty measurements remain missing. A descriptive 120-second linear extrapolation uses recent regular measurements, with persistence displayed separately; it has no field-validated confidence interval. The sample is explicitly simulated.

Run: `pip install -r product/requirements.txt` then `gunicorn --chdir product app:application --bind 0.0.0.0:8000`. Tests: `cd product && python -m unittest -v`.

API: GET /api/health, GET /api/evidence, POST /api/analyze (JSON with csv string and optional thresholds keyed by channel). No account, persistent backend database, live telemetry ingestion, or verified source-specific inference. Requests are processed in memory; do not upload identifiers or sensitive telemetry. The actual archived research results remain separate. No new scientific acceptance or deployment certification.

## v0.2 — Local garage

Users can add up to 12 vehicle aliases, select a vehicle, explicitly save up to 20 computed reports per vehicle, reopen/export or delete reports, and clear all local data. Reports contain downsampled measurements, not raw CSV. Nothing is automatically saved; data stay in browser localStorage, which is not encrypted or account-protected. Do not use on a shared device or store sensitive telemetry. Illustrative and user-uploaded sources stay labeled. Switching vehicles invalidates in-flight results. No cloud synchronization or login. Run JavaScript state tests with `node --test product/garage.test.cjs`.

## v0.4 — Research replay

/replay and GET /api/replay expose the existing 10 sparse source streams / 15 archived representative results from examples/research_replay. Each stream's bytes are checked against scenario.json before results are returned; source identity, clock, task and row provenance are preserved. This is not original archive reattestation, continuous telemetry, fresh inference or physical diagnosis. Missing estimates remain unavailable. A hash mismatch produces HTTP 503. Playback order is per stream only, with a presentation cadence unrelated to real clocks. Cloud account remains disabled without verified dedicated configuration.

## v0.5 — laboratory ML

New experimental Ridge regression (alpha 1), fit on the existing NASA secondary CSV, predicting five-cycle capacity change from latest capacity and five-cycle change. Fixed cell-separated train B0005/B0006/B0007 and held-out B0018; standardization uses training rows only. /api/ml/model reports actual computed held-out MAE and persistence MAE, /api/ml/predict accepts six consecutive compatible lab-cell capacities and abstains outside the training feature envelope. No EV pack transfer, interval, RUL or field diagnosis. Overlapping test windows are not independent observations. This is a new product research model, not promotion of the original research models. No claim of beating baseline until metrics are inspected.

## v0.6 — Maintenance center

/maintenance uses the existing local garage store. Explicitly create one review task per saved report/channel with recorded threshold breaches, set open/in progress/closed, save a non-sensitive note, filter, export and delete. Up to 60 tasks per vehicle; source labels preserved; deleting a vehicle or clearing the garage removes tasks. Removing a report retains the task's counts-only reference. Legacy garage records migrate in memory. Best-effort stale-tab protection (not transactional multi-tab locking). No automatic diagnosis, repair instruction, vehicle safety decision, push notification or cloud sync. Closing a task is a user workflow status only. Tests: node --test product/maintenance.test.cjs.

## v0.7 — Interactive EV explorer

/vehicle is a dependency-free orthographic 3D mesh projected into SVG, with rotation, tilt, zoom, body outline, component selection and keyboard-accessible controls. Reads one selected saved local vehicle report, not a live vehicle. Missing data remain unavailable, illustrative provenance remains labeled. All geometry and component placement are generic and not manufacturer-specific; this is not a calibrated digital twin. No new model inference, diagnosis or safety certification. Six JS state/geometry tests and two HTTP page tests. No external CDN.

## v0.8 — Temporary live telemetry

/live supports browser-generated illustrative streaming or external unverified HTTP producers. POST /api/live/sessions creates a 30-minute session; POST and GET /api/live/sessions/{id}/samples require separate write/read bearer keys respectively; DELETE /api/live/sessions/{id} requires write key. Temporary SQLite shares state across workers on a single instance, not durable or multi-instance storage. Hashed keys; 600 samples per session, 30 concurrent sessions and five writes/s per session. Expired sessions reject access; cleanup on subsequent successful transactions, not guaranteed host-level secure erase. Anonymous session creation can exhaust capacity; production abuse protection is not implemented. No OBD/MQTT adapter, vehicle identity verification, trained inference, fault diagnosis or cloud sync. Use non-sensitive data only.

## v0.9 — Unified workspace

Shared server-rendered navigation, styling and local garage context on all seven module routes. Overview uses the selected vehicle's latest saved report only, with explicit source label and missing measurements; no inferred health score. Counts of open and in-progress tasks are local workflow counts, not diagnoses. Research, lab, temporary streams and cloud accounts remain separate data contexts. Existing import/analysis, garage, replay, lab inference, maintenance and EV explorer preserved. Four state tests and three HTTP tests. No cloud or physical vehicle integration implied.

## v1.0 RC1 — hardening and browser acceptance

Global creation budget of six accepted sessions per minute (shared, not per-user or DDoS protection); cross-site browser requests and duplicate JSON keys rejected; stale latest measurements suppressed after 10 seconds, hidden when polling stops; framing denied. Browser acceptance exercises the real local HTTP application in Chromium with illustrative input, local garage and task lifecycle, vehicle selection, lab prediction, archived replay, temporary stream and disabled cloud. Three viewport widths. Screenshots are CI artifacts. No physical EV connection or production security certification. RC is not final until CI and deployment verification pass.

## v1.0 — research release candidate for publication

Quick start at /guide, eight-route browser acceptance, 100-second defense script in DEFENSE_DEMO.md, and manual public smoke workflow. Public smoke verifies the exact deployed version, routes, analysis, laboratory inference and archived replay; optional live check uses one illustrative temporary session and deletes it. Version identifier does not imply production certification or new scientific acceptance. Cloud and physical vehicle integration remain unavailable.

## v1.1 candidate — original Iteration 15 Ridge integration

The original B0005 held-out folds at +5/+10 cycles are reconstructed with the same seven features, population standardization and Ridge alpha=10, using B0007/B0018 as fit cells and B0006 as separate calibration cell. Fixed archived selected model, no new selection. The runtime requires numerical parity (1e-7 percentage points) on every archived prediction and interval endpoint before exposing historical-origin recomputation. 311 archived windows checked. No arbitrary vehicle input, no failure risk, no claim of calibrated coverage or new independent evaluation. The existing v0.5 laboratory input model is separate. GET/POST /api/ml/original. Tests and browser acceptance required before deployment.

## v1.2 candidate — original MOTOR-B fold 2

Reconstruct original PRONOSTIA Ridge(alpha=10) from committed causal features using the original fit+tuning bearings, separate calibration bearing and held-out Bearing1_2. Check 836 predictions and empirical interval endpoints against the compressed original archive at 1e-7 tolerance before enabling historical recomputation. No new model selection; negative held-out result retained (Ridge MAE log 0.06433 vs persistence 0.04801). No raw sensor adapter, RUL, physical EV prediction or interval guarantee. GET/POST /api/ml/motor. Await CI before deployment.

## v1.3 candidate — Inverter evidence and gated original inference

GET /api/ml/inverter exposes the archived four-device aggregate metrics without claiming fresh inference. POST is unavailable until an operator explicitly provisions a trusted, SHA-pinned JSON bundle. Original package is not committed. Offline `python scripts/export_inverter_product_bundle.py --package-root <trusted extracted package> --output <new file>` uses integration dependencies and verifies all original hashes before deserializing; exports only Device2 task-A Ridge coefficients and historical capture features after 159 parity comparisons, no retraining. Set HEALTHCAR_INVERTER_BUNDLE and HEALTHCAR_INVERTER_BUNDLE_SHA256 only after confirming redistribution rights and verifying the original package. No public uploads. Export has not been exercised without the missing package; optional inference stays disabled. Task B archival persistence results shown only. Not field validation.

## v1.4 candidate — Thermal research evidence and private inference

GET /api/ml/thermal presents archived equal-vehicle rounded MAE, baseline and pooled interval coverage by horizon (10/30/60/120 s, 169208 original target-eligible predictions). The public POST route fails closed (503); no original models or source measurements are deployed. Source CC BY-NC 4.0, individual records and models remain private. With trusted original Thermal ZIP and integration dependencies, `python scripts/run_thermal_product_local.py --original-thermal-zip <approved ZIP> --origin 0 --output <new private JSON>` selects CUP2_00305 +120s, authenticates archive/members and requires all 263 historical predictions/intervals to match before recomputing a single historical origin. This new local script has not run against the missing archive. No claim of new field acceptance or live cooling-system fault diagnosis.

## v1.5 candidate — Charging evidence

GET /api/ml/charging exposes original separate A controlled-current and B reported technical-termination metrics, retrospective identifier transfer and historical replay counts. POST fails closed (503); original frozen HGB/current bundles and session/source histories are absent from this server. Rounded B metrics are explicitly from the archived report. No new model fit or inference. Private reproducibility uses existing docs/CHARGING_RUNTIME.md and scripts/audit_charging_risk_original_frozen.py (trusted original archive and integration dependencies; all 155841 session events, no physical fault diagnosis). All five research components now have product-facing modules; only Battery and Motor original selected folds are executable on public server, Inverter requires verified bundle, Thermal/Charging remain private original execution. Do not call all five models integrated or field validated.

## v1.6 candidate — Unified Model Center

/model center is available at /models, backed by GET /api/models. Five component groups; readiness derives from actual component metadata and parity checks, not static success flags. An unavailable component does not fabricate metrics or invalidate the remaining components. Search, status filtering, deep links to the original experiment, reference hashes, and read-only JSON export. Different units, source domains and sample-count definitions remain explicit; no aggregate model performance or vehicle health score. No new training, deployment of absent models or physical validation. The browser workflow covers nine routes at three widths.

## v1.7 candidate — Local Reports Center

/reports builds a deterministic read-only summary of a single selected saved measurement report and its linked review tasks in the browser. Validates counts, units, provenance, latest status and saved trend contract. Completeness counts only recorded channel values; breaches count per-channel measurements, not distinct incidents. Missing channels and missing latest readings remain explicit. JSON export and browser print dialog; no raw CSV, task notes, unrelated reports, research predictions or cloud uploads. No LLM, no health score, no trained-model inference, no safe-to-drive decision. Added five state tests and a tenth browser route with isolation/export checks. Await CI.

## v1.8 candidate — Local Alert Center

/alerts derives one review group per valid saved report/channel with at least one recorded user-limit breach. Distinguishes latest breach, earlier breach and missing latest measurement; latest always refers to that saved report, not live state. Filter component/state/task, create tasks via existing garage duplicate prevention and stale-tab write guard, export complete local queue without notes, raw CSV or internal report IDs. Invalid report groups are excluded with count; deleted reports leave existing orphan tasks in Maintenance. No unique-incident counts, no push/background notifications or diagnosis, no cross-source research/live merging. Five state tests, eleventh browser route including create/filter/export/vehicle isolation. Await CI.

## v1.9 candidate — Fleet Management

/fleet shows the browser-local inventory of up to 12 vehicles, validates each newest saved report without fallback, keeps per-vehicle sources/times/units and review workload separate, and offers search/status/task filters, channel comparison, vehicle selection and navigation to existing reports and tasks. No ranking, unique-fault aggregation, cross-vehicle ML, technician assignment or shared accounts. Export excludes task notes, raw CSV and internal vehicle IDs. Five unit tests and twelfth browser route, including two-vehicle isolation, filters, export and navigation. Await CI.

## v2.0 candidate — stabilization

Source/input epochs invalidate analysis and laboratory ML output on changes; invalid or failed recomputation leaves no exportable current result. Asynchronous file reads cannot overwrite newer source selections; same-file retry works. Historical controls lock while running and clear displayed output when selection changes. Mobile navigation collapses with keyboard-accessible toggle. Public smoke supports exact v2.0 and 12 routes, parity-backed historical inference, registry and fail-closed components. Browser tests now upload a real synthetic CSV fixture, inspect exported contents, reject malformed/contradictory input and simulate late responses. No new field acceptance, cloud or physical vehicle connection. Await CI and independent public verification.

## v2.1 candidate — Vehicle cockpit

/cockpit is a standalone touch-oriented driver-facing view inspired by automotive service interfaces, with original conceptual EV schematic, five component buttons, selected saved-report values and source labels, charts, local extrapolation and task creation. Explicit simulated preview uses the actual analysis API, never persists to the garage or enables task creation. Dark/light toggle; engineering workspace remains separate. No vehicle control commands, OEM geometry, new live ML or physical safety certification. Browser acceptance exercises saved and simulated views and three viewport widths. Corrects public smoke Inverter POST body: a valid historical origin must be supplied before the absent bundle yields 503. Prior 2.0 public smoke failed on this malformed request despite Render live status. Await CI and public verification.

## v2.2 candidate — procedural 3D vehicle cockpit

Original depth-sorted SVG projection with shaded body/cabin, wheels, X-ray, exterior, separated systems and retained top view. Drag or keyboard sliders for rotation/tilt/zoom, reset and expanded focus layout. Selected component stays bound to existing report inspector. No OEM CAD, no WebGL or calibrated digital twin, no physical vehicle connection or service commands. Added geometry and browser interaction tests. Await CI.

## v2.3 candidate — WebGL cockpit

GPU triangle rasterization of the original procedural mesh with per-face illumination, opaque depth test and separate translucent draw pass. On-demand redraw, fixed 1200x675 framebuffer, component picking, user-selectable SVG compatibility mode and automatic fallback on WebGL context loss. Software WebGL browser CI is not proof of physical GPU performance. No photorealistic CAD asset or actual vehicle integration. Depends on the v2.2 SVG visibility fix; await both sets of acceptance checks.

## v2.4 candidate — detailed procedural fastback

Original interpolated body and cabin sections, wheel-arch clearance, 32-segment tires, rim bands, brake discs and ten spokes per wheel, glass roof, light and trim surfaces. Shared-vertex illumination for WebGL and averaged face shading for SVG; five internal component meshes and view modes preserved. New geometry checks and exterior/X-ray screenshot coverage. No licensed external model or OEM CAD; stylized geometry rather than photorealism. Depends on v2.3 acceptance.

## v2.5 candidate — component inspection

Isolated, centered, automatically scaled conceptual component view (WebGL and SVG), with rotation, zoom and back-to-vehicle action. The selected component remains linked to saved measurement statistics and deterministic review guidance. Distinct research links explain target/source differences, no fusion of unrelated research outputs with vehicle measurements. No fault diagnosis, safety clearance, OEM internal design or service commands. Adds geometry and browser checks; depends on v2.4 acceptance.

## v2.6 candidate — System Check

Explicit on-demand deterministic review of the five component groups in the selected validated report or labeled synthetic preview. Four mutually exclusive states (recorded deviations, missing latest, no user limits, within limits); earlier deviations remain visible when latest data is missing. Show channel completeness, local trend, linked task status, and open isolated component inspection. Export read-only JSON; invalidate results on source/report change. No artificial scan timer, physical diagnosis, safety clearance, vehicle commands or new ML inference. Added unit/browser tests; await CI.

## v2.7 candidate — Predictive Intelligence

Cockpit disclosure panel with selected report local trend and persistence, no invented interval; source-separated model registry metrics; explicit historical origin selection and actual parity-verified Battery/Motor API recomputation with empirical intervals, no EV pack or traction motor transfer. Inverter/Thermal/Charging remain archive-only on current deployment. Invalidates historical results when component, origin or report changes. No physical failure prediction or service commands. Unit/browser checks; await CI.

## v2.8 candidate — Maintenance Assistant

Local-vehicle worklist of validated saved-report deviations, linked status and task records with report provenance. Selected report first; then latest recorded deviation, latest missing with earlier deviations, earlier deviation, and saved time. Not physical urgency/severity. Invalid reports excluded; retained orphan task count references labeled. Filter by component, inspect exact report, export notes-free JSON, existing Maintenance Center manages changes. Synthetic preview hides all saved-vehicle worklist data. No LLM or new vehicle diagnosis, no actual service completion history. Added unit/browser tests; await CI.

## v2.9 candidate — cockpit UX redesign

Five dedicated in-page views with sticky touch navigation, shared vehicle/report/source context, enlarged 3D area, compact component measurement badges, separate predictions, check, worklist and data panels. Review-to-component links return to Vehicle without reloading; engineering tools remain in the dock. Responsive checks exercise all five views at three widths. Existing source separation and limitations unchanged. Await CI; visual quality and usability on real automotive displays have not been validated.

## v3.0 candidate — integrated demonstration release

Quick labeled synthetic preview and source chooser from cockpit header; explicit preview exit; no stale local worklist after invalid garage reload; no-data task explanation; shorter landscape viewport navigation and focus affordance. Browser acceptance covers first-use preview, exit, delayed analysis response after cancellation, invalid storage and all five views. Existing research boundaries and disabled cloud unchanged. No actual vehicle connection. Await CI and independent public smoke before declaring release accepted.

## v3.1 candidate — visual refinement

Refined navy/graphite design, original inline vector component icons, numerical camera readouts, three explicit camera presets, renderer-independent view labels, structured stage background, compact controls, and shorter landscape viewport layout. No external assets, no new model claims. Added camera preset interaction and 1280×600 landscape screenshot/overflow checks. Visual inspection on physical displays remains unverified; await CI.

## v3.2 candidate — cinematic transitions

460 ms eased camera presets, shortest-arc yaw, animated body opacity, selected-system lift and isolated component framing. Manual controls interrupt motion. Motion toggle, OS reduced-motion preference, top view and SVG fallback use instant transitions. No external assets or new diagnostics. Geometry interpolation and browser interaction tests; actual frame rate and appearance on physical displays not measured. Await CI.

## v3.3 candidate — component visual design

Original conceptual battery tray/modules/rails, motor housing/ribs/shaft, inverter heat-sink/terminals, radiator fins/headers/ports and charging enclosure/connectors. Distinct selected material colors in WebGL and SVG, component-specific construction labels, bounded mesh tests and five browser screenshots. All geometry is illustrative, not an OEM part model or fault evidence. Depends on v3.2 acceptance; await CI.

## v3.4 candidate — technical visualization

Switch between the existing 3D scene and static conceptual electrical/thermal relationship diagrams. Five interactive keyboard-accessible component nodes select the existing measurement detail panel; source-labeled latest readings are independent channel values. Links contain no measured magnitude, flow or direction, and are not OEM topology. Tests cover source separation, diagram navigation and screenshots. Await CI.

## v3.5 candidate — live cockpit integration

Separate temporary telemetry mode in cockpit, illustrative stream creation and read-only attachment to an existing session. In-memory keys, bounded request timeout, two-second polling and local age watchdog hide latest values and plots after >10 seconds or request failure. Live labels and technical diagrams read only the latest sample, no carry-forward, no report conversion, tasks, limits or model inference; report/check/prediction/maintenance context disabled while streaming. Owned sessions explicitly delete; attached sessions detach without mutation. Creation/deletion ambiguity remains bounded by server expiry. Unit/browser acceptance includes missing/stale data, owned deletion and reader detach. Await CI.

## v3.6 candidate — intelligent monitoring

Validated, aligned saved-report display series (up to 401 points, potentially downsampled), exact point scrub/play/step and next displayed deviation; five component values and technical diagrams synchronize to selected timestamp. No interpolation, no full-event reconstruction; explicit display/full report counts. Playback is fixed 600 ms per displayed point, not original time. Source reset and navigation stop playback; tasks and live mixing prevented. Unit/browser tests; await CI.

## v3.7 candidate — cockpit alert context

Sixth cockpit view integrates existing validated saved-report review groups, filters, exact report/component inspection, retained displayed deviation timestamps and linked task creation. No duplicate event store; display-point count is not the full deviation count. Preview/live data excluded. Export omits internal report IDs and notes. No physical fault alerts or background notifications. Unit/browser tests; depends on v3.6 CI.

## v3.8 candidate — source-separated vehicle overview

Compact vehicle overview with available channel count, selected report deviation count, linked active tasks and local extrapolation availability. Context switches explicitly for no data, preview, historical point and temporary live stream. Historical point deviations count channels, not full-report records; live has no limit assessment. Separate model catalog readiness, no overall health or safety score. Quick navigation to relevant existing panels. Unit/browser tests; depends on v3.7 acceptance.

## Cockpit alert review ordering candidate

Three view-only orderings: review workflow (task status, then recorded measurement state), newest saved report, and selected report first. Existing filters and full queue export are preserved. Sorting is not fault severity or urgency. Preview and temporary live streams remain excluded. Ported narrowly from #160 onto current main; no model or source changes. Unit and browser regression required before release.

## Guided cockpit demo candidate (defense consolidation)

Explicit opt-in six-step guided walkthrough of the existing synthetic analysis API, component inspection, measurement review, retained timeline, research predictions and maintenance guidance. No automatic research inference, physical diagnosis, live connection or persisted preview records. Exit and source reset; disabled during live mode. Ported narrowly from #155; current version and newer product features remain intact. Require new product/browser CI. Public smoke remains version-scoped to the previously deployed product until a new deployment is verified.


## Defense product branch reconciliation (11 December 2026)

Preserve the 22 public-only workspace/Drive edition and conceptual geometry files exactly from deployed `9edd07b`, together with current main alert ordering and guided demo. The cockpit overlap was styling-only on the deployed side (verified by removing the CSS block and matching the common ancestor byte-for-byte); browser acceptance combines the deployed workspace navigation checks and current guided-tour assertions. This is an integration candidate, not a new deployment until CI and Render verification. No changes to API, models, cloud configuration or dependencies.
