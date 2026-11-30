# Tarmeem Release Hardening Audit

## Scope

This audit covers the Django/DRF API, workspace isolation and roles, durable scan jobs, repository webhooks and OAuth, React production build, Docker packaging, and Render service topology. The changes are on `full-review-hardening`, based on `origin/pr23`; `pr23` was not modified.

## Confirmed fixes

- Added centralized workspace role checks. Administrative operations now require `ADMIN` or `OWNER`, developer operations require `DEVELOPER` or higher, and assistant approval requires an administrator.
- Added regression coverage for Viewer denial and workspace isolation.
- Added the same filename, extension, size, selected-engine, and supported-engine validation to durable scan-job creation that the direct scan endpoint uses.
- Added OAuth state issuance time, a ten-minute expiry window, and one-time state consumption after a successful callback.
- Added delivery idempotency protection for repository events using a conditional database uniqueness constraint. Webhook signatures remain mandatory before an event is accepted; pending integrations are retained for the pre-OAuth webhook setup flow.
- Converted the Render worker command to support a persistent polling loop while preserving one-shot mode for tests and maintenance jobs.
- Changed the frontend Docker build from `npm install` to `npm ci` and stopped suppressing `collectstatic` failures.

## Verification

- `python manage.py check` — passed.
- `python manage.py makemigrations --check --dry-run` — passed.
- Django suite — **125 tests passed** (including the new RBAC regression tests).
- `npm run typecheck` — passed.
- `npm run build` — passed.
- `git diff --check` — passed.
- `pip-audit -r requirements.txt` — no known vulnerabilities found.
- Bandit — 0 Medium/High findings. The remaining Low findings are documented intentional subprocess use for local analyzers and static provider URLs, plus a response marker flagged as a false positive.

## Remaining production work

- Configure and verify Render secrets for SMTP and provider OAuth applications; credentials and deployment URLs are intentionally not fabricated here.
- Run a live Render smoke test with PostgreSQL, Redis, SMTP, and provider webhook deliveries after secrets are connected.
- Keep `pip-audit -r requirements.txt` in CI so dependency findings remain visible on every release.
- Add provider-specific webhook replay-window storage if a provider sends delivery identifiers inconsistently or omits them.
- Complete API-wide error-envelope and request-ID body standardization, and generate a fully typed OpenAPI document from the final serializers.
- Review the legacy Django template fallback for removal after confirming the React bundle is always present in deployment.

This document does not claim that the product is universally production-ready without the external-provider smoke tests and secrets validation listed above.
