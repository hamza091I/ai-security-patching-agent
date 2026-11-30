# Tarmeem — Productization Plan

## Product direction

Turn the project into a sellable software security platform with a clear, human-facing identity: **Tarmeem**. The product supports engineering and security teams through a practical loop: Scan → Explain → Prioritize → Propose a fix → Re-scan → Report. Internal Python/Django names remain stable so imports, migrations, and CI do not break, while the visible identity and product copy stay human and avoid unnecessary AI-centric language.

## Architecture target

- Django REST Framework is the single source of truth for the backend and API contracts.
- React + TypeScript + Vite is the standalone frontend in `frontend/` and consumes versioned APIs.
- Django serves the production SPA build with a clear fallback for non-API routes.
- Multi-tenant access is enforced at the organization and project level for every query.
- Scan jobs are durable and run through a worker process, with a Redis/Celery adapter available instead of performing heavy scans inside requests.
- PostgreSQL is the production database; SQLite is used only for development and tests.
- OAuth and email secrets never enter the repository; they are supplied through environment/config declarations.
- Docker and IaC are processed through an independent analysis path with safe patch proposals; submitted code is never executed.

## Visual direction

### Candidate styles

- **Midnight Operations** (0.04): a sharp, dense dark operations console with cyan signals and amber/red severity.
- **Human Signals** (0.07): a dark security interface with mint and coral accents and direct, lightly playful language without becoming childish.
- **Quiet Enterprise** (0.06): a lighter interface with calm tables, measured risk colors, and less motion.

### Chosen style: Human Signals

- **Design movement:** Editorial security console; information-dense but with clear hierarchy and breathing room.
- **Core principles:** evidence first, action over decoration, readable under pressure, progressive disclosure.
- **Color philosophy:** ink/navy foundation, mint for safe signals, amber for warnings, coral for risk, and violet for analytical detail.
- **Layout paradigm:** fixed sidebar and content canvas with asymmetric rows; the scanner workspace receives the most space and is surrounded by context cards.
- **Signature elements:** signal-line gradients, severity chips, and a code window with line focus.
- **Interaction philosophy:** every result leads to a clear action: inspect, assign, patch, re-scan, or export.
- **Animation:** short 160–240ms transitions; shimmer only during loading; no motion that interferes with security work.
- **Typography:** Inter/Manrope for the interface and JetBrains Mono for code and technical numbers.
- **Brand essence:** “Make security understandable before it becomes a blocker.” The personality is clear, human, and alert.
- **Brand voice:** direct language that explains evidence and the next step without panic.
- **Wordmark and logo:** a signal/check mark inside a patch bracket with the Tarmeem wordmark.
- **Signature brand color:** `#62e6c4` mint signal.

## Product pages

1. `/login`: professional sign-in with session state and password reset.
2. `/signup`: account creation requiring Gmail (`@gmail.com`) in the first commercial release, with an email verification contract.
3. `/app`: Overview dashboard with risk posture, recent scans, projects, and queue health.
4. `/app/scan`: scanner workspace with Python, JavaScript, TypeScript, and IaC/Docker engines, editor, results, patch proposal, and re-scan flow.
5. `/about`: product cards covering workflow, architecture, mission, and measured gradient transitions.

## Backend/API hardening

- Add a session bootstrap endpoint for React.
- Standardize the v1 API error envelope and request IDs.
- Enforce Gmail validation during registration with normalized unique email handling.
- Make verification and password reset use a production-capable mail backend; use the console backend only locally.
- Harden password reset, CSRF, session cookies, security headers, and CORS/allowed origins.
- Add a scan input contract covering filename, language, engine, size, timeout, and idempotency.
- Add IaC/Docker language detection, engine selection, and patch proposal contracts.
- Expand IaC/Docker rules through an organized taxonomy instead of scattered regexes.
- Review tenant ownership for every project, scan, finding, report, and integration endpoint.
- Add pagination, filtering, and sorting limits for reports and findings.
- Provide health, readiness, metrics, and structured audit events for sensitive operations.

## Frontend implementation

- Create `frontend/` with React, TypeScript, Vite, and React Router.
- Use a typed API client, auth context, route guards, and query/loading/error states.
- Build reusable components such as AppShell, StatCard, FindingTable, CodeEditorPanel, EnginePicker, PatchDiff, EmptyState, and Toast.
- Replace the inline JavaScript/template monolith with a testable React interface.
- Keep Django templates as a compatibility shell or redirect, not as the new product interface.
- Add `frontend/public/manus-routes.json` and keep it synchronized with the routes.
- Add responsive behavior for phone and tablet, keyboard focus, reduced motion, and ARIA labels.

## Naming policy

Internal modules will not be renamed to random jokes because that would break imports, migrations, and CI. The visible identity and UI copy use **Tarmeem** with clear, human language, while technical files retain explicit names such as `syntax_validator.py`, `scan_jobs.py`, and `provider_oauth.py`.

## Delivery stages

1. Baseline and API contracts.
2. Scanner engine expansion for IaC/Docker and patch proposals.
3. React foundation and authentication flows.
4. Dashboard, scanner workspace, findings, projects, reports, and About page.
5. Production configuration, Docker/static serving, and email/OAuth configuration contracts.
6. Full tests, typecheck, build, security checks, HTTP smoke tests, and documentation.
7. Deployment preparation; a public URL requires a chosen hosting target, domain/HTTPS settings, Gmail/SMTP credentials, and owner approval for publication.
