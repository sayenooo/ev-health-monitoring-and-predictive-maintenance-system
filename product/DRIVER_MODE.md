# Driver Mode — product candidate

A separate driver-first experience at `/driver`, without replacing the existing research cockpit. Start with no measurements, choose an explicitly illustrative sample drive or analyze a non-sensitive CSV using the existing stateless /api/analyze service. Five measurement cards, recorded deviations, missing states, documented user-defined review limits and optional local linear extrapolation. No invented overall health percentage, range, battery SOH, actual connection or safety clearance. Imported CSVs have no default limits; sample limits are illustrative. Clear removes the current in-memory report. No new model training or cloud persistence.

Run the existing local server using [product instructions](README.md) and open http://127.0.0.1:8000/driver. The separate research cockpit and academic RC4 are unchanged. Candidate browser acceptance registered for 1440 and 390 pixels, CI pending. Deployment remains unchanged until verified and reviewed.
