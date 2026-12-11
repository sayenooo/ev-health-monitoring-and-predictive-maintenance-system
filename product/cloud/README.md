# HealthCar v0.3 — cloud account preparation

Status: schema candidate only; no project created, no live database, no authentication UI or production cloud integration. Existing local product is unchanged. Supabase organization selection and cost approval (if nonzero) are prerequisites. Do not apply to ActivityMap or any shared production database.

## Provisioning
1. Create a dedicated HealthCar project in the selected organization. Use a nearby region. Verify healthy status and configure permitted email sign-up/confirmation, redirect allowlist, abuse/rate limits and SMTP before enabling public accounts.
2. Review and apply setup.sql only in the dedicated project. Run verify_schema.sql and security advisors. The setup is intentionally not idempotent; do not rerun against an existing schema.
3. Use an official pinned client with lockfile. Only publishable key in the browser, never service_role/secret. Verify session management and log-out, expiry, email confirmation and account deletion. Do not store sensitive telemetry. No automatic upload or migration of local reports.
4. Add authenticated vehicle CRUD and explicit report saving. Report rows are immutable except deletion. Composite owner/vehicle foreign key prevents cross-account associations. JSON checks are shallow safeguards, not attestation of the server's calculations or privacy validation. Validate a strict allowlist of report fields in the application and set rate/storage quotas before public launch. Never accept raw CSV or vehicle identifiers for cloud storage. Existing local limits do not enforce cloud quotas.
5. Verify two separate synthetic user accounts A and B via real authenticated REST calls: anon cannot read/write; A creates A vehicle and report; B cannot read/edit/delete A resources or attach B report to A vehicle; A cannot set user_id to B or edit ownership; own data CRUD works; deleting A vehicle deletes A reports only; sign-out and expiry deny access; anonymous authenticated identity denied. Verify with positive read-back as owner. Test no secret key shipped to browser. Delete synthetic test data/users after verification.
6. Only after the above checks pass, enable cloud mode and deploy. Maintain local-only functionality if cloud service unavailable.

Reference: https://supabase.com/docs/guides/database/postgres/row-level-security

Full scientific and diagnostic limitations are unchanged. No independent EV inference, field acceptance, or production security certification is claimed.

## Provisioning attempt and gated account candidate

The requested separate free project creation was rejected by Supabase's two-active-free-project limit. No project was created; no existing project was paused, removed, upgraded or modified. The candidate account page and direct browser REST client remain disabled unless HEALTHCAR_CLOUD_ENABLED=true and valid dedicated HEALTHCAR_SUPABASE_URL and HEALTHCAR_SUPABASE_PUBLISHABLE_KEY are configured. Do not set these flags until real two-account tests, email delivery, abuse controls, quotas, and advisor checks are complete. Tokens are in memory only; no refresh or password reset implemented. Saved report summaries contain channel counts and states only; no raw or downsampled measurements. No automated migration of local reports. Mock tests validate request construction, not live Auth, CORS, database isolation or email delivery. The account page is a gated implementation candidate, not a working cloud release.

## Session boundary hardening (12 December)

Local logout invalidates the in-memory token and generation before any network wait. In-flight private responses from the old session are rejected; a delayed logout cannot invalidate a newer login. A remote logout failure leaves local credentials cleared but is not proof of server-side revocation. Four new mocked concurrency and failure tests cover these boundaries; real authenticated REST and tenant isolation are still required. A renewed free project creation attempt on 12 December was rejected by the active-project limit despite the quoted $0/month cost. No existing projects or billing settings changed. Cloud mode remains disabled.
