# Productization TODO — Tarmeem

## Outcome 1 — React product shell and route contract

- [x] Create a standalone React + TypeScript + Vite frontend with a working build served by Django in production.
- [x] Provide `/login`, `/signup`, `/app`, `/app/scan`, and `/about` with usable route guards and loading/error/empty states.
- [x] Provide a complete `manus-routes.json` synchronized with the application routes.
- [x] Remove dashboard dependence on inline JavaScript while preserving API compatibility.

## Outcome 2 — Human product identity

- [x] Apply the Tarmeem display name and clear, human product language throughout the UI, About page, and onboarding.
- [x] Keep internal modules stable when imports, migrations, or CI depend on them; technical file names remain clear and professional.
- [x] Apply a readable dark visual system with responsive behavior, accessibility, and reduced-motion support.

## Outcome 3 — Authentication and account safety

- [x] Require email and enforce Gmail-only signup, with normalized uniqueness and clear validation errors.
- [x] Provide React login, logout, and session bootstrap flows.
- [x] Provide production-ready email verification and password reset contracts with a clear local fallback.
- [ ] Harden CSRF, sessions, security headers, rate limits, and account-existence privacy consistently across all flows.

## Outcome 4 — Scanner workspace

- [x] Provide an engine picker for Python, JavaScript, TypeScript, and IaC/Docker without a select-only UX.
- [x] Pass filename, language, and engine through a typed API contract with size and extension validation.
- [x] Display findings, severity, CWE, evidence, diagnostics, patch proposals, rescan status, and review requirements.
- [ ] Add durable scan-job polling with progress, retry, and failure states to the React workspace.

## Outcome 5 — IaC and Docker scanning

- [x] Add language detection and an organized rule path for Dockerfile, Terraform, Kubernetes YAML, and Compose YAML.
- [x] Detect a practical set of misconfigurations with severity, recommendations, and line evidence.
- [x] Create conservative patch proposals that never execute code or modify files automatically.
- [x] Add positive and negative tests without breaking Python, JavaScript, or TypeScript behavior.

## Outcome 6 — Backend/API product hardening

- [ ] Standardize the API v1 error envelope, request IDs, pagination, and filtering.
- [ ] Review ownership and tenant scoping across projects, scans, findings, reports, and integrations.
- [ ] Improve health, readiness, metrics, audit logs, idempotency, and timeouts.
- [ ] Update OpenAPI and README with the React contracts and production environment requirements.

## Outcome 7 — Product surfaces

- [x] Build an Overview dashboard with risk posture, recent scans, and queue health cards.
- [ ] Build usable React sections for Findings, Projects, Reports, Integrations, and Settings.
- [ ] Build an About page with workflow, architecture, and mission cards using measured color transitions.

## Outcome 8 — Production readiness

- [x] Separate development, test, and production settings with PostgreSQL and Redis/Celery configuration.
- [x] Update the Docker image to install and build React, run Django/Gunicorn, and expose a health endpoint.
- [x] Configure mail, OAuth, allowed hosts, CORS, and HTTPS through environment declarations only.
- [x] Document the Gmail/SMTP, GitHub OAuth, and public HTTPS requirements before deployment.

## Outcome 9 — Verification and delivery

- [ ] Run Django checks, migrations, the full test suite, coverage, Bandit, pip-audit, frontend typecheck, and frontend build.
- [x] Run HTTP smoke tests for auth, dashboard, scanner, and health routes.
- [x] Review the repository for secrets and unsafe production debug defaults.
- [ ] Create a clear commit and push to GitHub after successful checks, then deploy only after user confirmation.
