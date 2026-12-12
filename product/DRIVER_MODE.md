# Driver Mode — product candidate

A separate driver-first experience at `/driver`, without replacing the existing research cockpit. Start with no measurements, choose an explicitly illustrative sample drive or analyze a non-sensitive CSV using the existing stateless /api/analyze service. Five measurement cards, recorded deviations, missing states, documented user-defined review limits and optional local linear extrapolation. No invented overall health percentage, range, battery SOH, actual connection or safety clearance. Imported CSVs have no default limits; sample limits are illustrative. Clear removes the current in-memory report. No new model training or cloud persistence.

Run the existing local server using [product instructions](README.md) and open http://127.0.0.1:8000/driver. The separate research cockpit and academic RC4 are unchanged. Candidate browser acceptance registered for 1440 and 390 pixels, CI pending. Deployment remains unchanged until verified and reviewed.

## Studio edition

Approved Tesla-inspired desktop composition: clean top navigation, white studio vehicle imagery, one compact five-system list, no duplicated summary grid or unsupported health score. The vehicle WebP is a cropped and optimized illustrative render from the approved concept, not a photograph of the connected vehicle or a manufacturer affiliation. Self-hosted, no external image request. The review action opens the first system with recorded deviations; it is not a driving recommendation. The same report/API behavior remains in place. Browser tests cover the asset, nav, review action and existing CSV/limits/reset workflows; viewport screenshots are retained in CI. No public deployment change.

## Driver measurement trends

A compact Predictions section reuses the existing /api/analyze local trend result, only when its method, 120-second horizon, null interval and persistence match the report. It displays last reading, estimated endpoint and difference; dashed projection and unchanged-reading baseline, not an invented historical series. Missing/short histories show unavailable, reset and errors clear projections. Synthetic sample coolant 43 to 61 °C (+18 °C) is illustrative. The underlying model is not validated, not trained ML, no fault likelihood, interval or maintenance deadline. Historical ML is separately linked through the model center. Browser acceptance covers the numeric values, source label, component selection and missing-data behavior at both widths. No deployment change.

## Maintenance review workflow

The driver queue is derived exclusively from the current report's recorded user-limit deviations. An explicit Mark reviewed action saves only report session identifier, component, source category, deviation count and review timestamp in a separate browser-local key, capped at 100 entries. Each analysis generates a new report identifier, so past reviews cannot silently clear a new report. Marking reviewed does not clear the deviation, perform service, or certify safety. No raw measurements, vehicle identity, or repair dates are stored. Sample and uploaded history are visibly separated by source labels. Clearing history requires confirmation; reset clears the active report but intentionally retains explicitly saved review history. Browser acceptance covers review, no duplicate action, both source labels, persistence, cancel and confirm clear, and reloading. Research workspace and deployment remain unchanged.

## Unified Studio design system

A self-hosted /studio.css defines typography, white and neutral-green surfaces, semantic review accents, control radius and common branding for Driver Mode, the research cockpit and all twelve public workspace pages. Driver Mode remains the simple entry; Research Mode retains grouped navigation and scientific controls. The cockpit defaults to the same light appearance, with an optional matched dark theme. Anchor navigation indicates the selected Driver section. No API behavior or frozen research assets are changed. Local-only private research servers and the archived academic kit are intentionally out of scope. Visual acceptance is pending CI and screenshot review.

## Focused Driver navigation

Five hash-addressable screens instead of a long stacked page. Overview keeps the approved studio hero and status panel; Vehicle shares the report panel and opens individual system details. Predictions, Maintenance and Data show only their own content. Navigation/back/forward changes the view without fetching a new report; in-memory analysis is not persisted on reload, while explicitly saved review history retains its previous behavior. Research Mode remains a separate full workspace. Data retains explicit sample and upload actions. Source and limitations remain visible. Browser tests cover focused views, report continuity and review workflow. Pending acceptance.
