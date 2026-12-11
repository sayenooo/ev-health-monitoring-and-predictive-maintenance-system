# Driver Mode — product candidate

A separate driver-first experience at `/driver`, without replacing the existing research cockpit. Start with no measurements, choose an explicitly illustrative sample drive or analyze a non-sensitive CSV using the existing stateless /api/analyze service. Five measurement cards, recorded deviations, missing states, documented user-defined review limits and optional local linear extrapolation. No invented overall health percentage, range, battery SOH, actual connection or safety clearance. Imported CSVs have no default limits; sample limits are illustrative. Clear removes the current in-memory report. No new model training or cloud persistence.

Run the existing local server using [product instructions](README.md) and open http://127.0.0.1:8000/driver. The separate research cockpit and academic RC4 are unchanged. Candidate browser acceptance registered for 1440 and 390 pixels, CI pending. Deployment remains unchanged until verified and reviewed.

## Studio edition

Approved Tesla-inspired desktop composition: clean top navigation, white studio vehicle imagery, one compact five-system list, no duplicated summary grid or unsupported health score. The vehicle WebP is a cropped and optimized illustrative render from the approved concept, not a photograph of the connected vehicle or a manufacturer affiliation. Self-hosted, no external image request. The review action opens the first system with recorded deviations; it is not a driving recommendation. The same report/API behavior remains in place. Browser tests cover the asset, nav, review action and existing CSV/limits/reset workflows; viewport screenshots are retained in CI. No public deployment change.

## Driver measurement trends

A compact Predictions section reuses the existing /api/analyze local trend result, only when its method, 120-second horizon, null interval and persistence match the report. It displays last reading, estimated endpoint and difference; dashed projection and unchanged-reading baseline, not an invented historical series. Missing/short histories show unavailable, reset and errors clear projections. Synthetic sample coolant 43 to 61 °C (+18 °C) is illustrative. The underlying model is not validated, not trained ML, no fault likelihood, interval or maintenance deadline. Historical ML is separately linked through the model center. Browser acceptance covers the numeric values, source label, component selection and missing-data behavior at both widths. No deployment change.
