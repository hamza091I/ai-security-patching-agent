# Tarmeem architecture

Tarmeem scans source files for security bugs, explains each one, and proposes a
fix that a person approves. This document is the map of how it's built and why.

## The big picture

```
 Browser ──HTTPS──▶ Cloudflare (DNS, TLS, CDN, WAF, DDoS, bot fight, Turnstile)
                         │
                         ▼
                   nginx (gateway / load balancer: rate limits, gzip, timeouts)
                    │              │
              app instance 1   app instance 2      ← stateless Django + gunicorn
                    │              │
        ┌───────────┴──────┬───────┴───────────┐
        ▼                  ▼                   ▼
   Postgres 16        Redis 7              Celery worker (+ beat)
   + pgvector         cache, rate limits,  scan jobs, emails, webhooks,
   + row level        sessions, job queue  publishing, retention, alerts
     security
```

Every app instance is **stateless**: sessions live in Redis + Postgres, files
are never written to local disk, so you can run 2 or 20 instances behind the
load balancer. The app, database and Redis run in the same region (Frankfurt
on Render) so every query is a short hop.

## Stack

| Layer | Choice | Why |
|---|---|---|
| Web app | React 19, React Router 7, TanStack Query, Vite | Code split per page, request de-duplication and caching, optimistic updates |
| API | Django 6.1 + Django REST framework | Mature auth, ORM, migrations, admin |
| API docs | drf-spectacular (`/api/docs/`, `/api/redoc/`) | Generated from the code, never out of date |
| Database | Postgres 16 + pgvector | Relational data, row level security, vector search in one place |
| Cache / queue | Redis 7 + Celery | Shared cache and rate limits across instances; durable background jobs |
| Server | gunicorn behind nginx, Docker | Simple, proven; nginx balances replicas |
| Edge | Cloudflare | TLS, CDN for hashed assets, WAF, DDoS and bot protection |
| CI/CD | GitHub Actions → Render | Tests, security checks, Docker build, deploy with smoke test + rollback |

Kubernetes is not used on purpose: two to four stateless containers behind
nginx (or Render's load balancer) cover the expected load with far less to
operate. The containers are ready for Kubernetes if that changes.

## Code layout

```
core_project/
  settings/        one file per topic: base, database, cache, security, api, services, logs
  middleware/      request ids, active workspace + RLS scope, access log, extra headers
  celery.py        worker + schedule
scanner/
  api/             HTTP endpoints, one file per area (auth, scans, findings, team, ...)
  models/          tables, one file per area (workspace, scans, accounts, integrations, knowledge)
  services/        the real work: scan runner, emails, captcha, 2FA, SSO, retries, idempotency
  analysis/        detection engines (AST, Bandit, JS/TS, catalog, IaC, secrets)
  patching/        whole-file patcher + a fix for every one of the 100 CWEs
  rag/             knowledge base search (pgvector embeddings, in-memory fallback)
  tasks.py         Celery jobs
frontend/src/
  pages/           one file per screen
  components/      shared UI pieces
  data/            everything that talks to the API
  hooks/           small reusable hooks
```

## How a scan works

1. `POST /api/v1/scan/` (or a queued `scan-jobs` job, or a webhook from GitHub/GitLab).
2. Input is validated on the server: size, file name, language, engine match.
3. Engines run on the text (never executed): AST, Bandit, JS/TS rules, catalog, IaC, secrets.
4. Duplicate findings are merged; each remembers **every** engine that found it (`detected_by`).
5. The patcher rewrites what it safely can; each finding gets a `fix`:
   `exact` (your line, rewritten), `pattern` (the safe pattern for that CWE and language) or `advice`.
6. Scan + findings are saved in one transaction (findings with a single bulk insert).
7. Critical findings trigger an email alert to workspace admins (background job).
8. "Explain this finding" streams a plain-words explanation over Server-Sent Events,
   from the local Ollama model when enabled, otherwise from the knowledge base.
9. "Send fix for review" creates a review. Only an admin can approve; approval re-scans
   the patched file (regression check). Nothing is ever applied automatically.

## Data and tenancy

* **Workspace** (`Organization`) owns everything. People join through `Membership` with a role:
  Owner > Admin > Developer > Viewer. API keys act as Developer and can't manage the workspace.
* **Row level security**: every request tells Postgres which workspaces the user belongs to
  (`app.org_ids`). Policies on 9 tenant tables hide other workspaces' rows even if a query
  forgets a filter. Background jobs run without the setting and see everything they need.
  Run the app as a normal Postgres role (superusers skip RLS).
* **Indexes** cover every hot query: findings by workspace + status + severity, by engine,
  scans by workspace + date, audit log by workspace + date, plus a GIN index on `detected_by`
  and an HNSW index for vector search.
* **Soft delete** for scans and projects (`deleted_at`), so mistakes can be undone.
* **Retention**: scans hold customer code, so a nightly job deletes scans older than
  `SCAN_RETENTION_DAYS` (default 180).

## Security

| Concern | What we do |
|---|---|
| Passwords | Argon2; 12+ chars, not common, not numeric, 3 character kinds; strength meter in the UI |
| Sign-in | Lockout after 8 failures per email (15 min), captcha after 3, generic error messages |
| 2FA | TOTP authenticator apps (encrypted secret, replay-protected) + 8 one-time backup codes |
| SSO | GitHub and Google with OAuth 2 state + PKCE; only verified emails link accounts |
| Sessions | httpOnly, Secure, SameSite=Lax, `__Host-` prefix on HTTPS, rotate on login |
| JWT | Not used on purpose: same-origin cookies are safer for a browser app (no token in JS). Machines use hashed API keys. |
| CSRF | Django CSRF on every state-changing request |
| CORS | Same-origin only; extra origins only via `CORS_ALLOWED_ORIGINS` |
| Headers | CSP (no inline scripts), HSTS (1 year, preload), X-Frame-Options DENY, nosniff, Referrer-Policy, Permissions-Policy, COOP, CORP |
| Input | Every endpoint validates with a serializer; parameterised queries only (Django ORM) |
| Output | React escapes everything; the explanation renderer builds elements, never `innerHTML` |
| SSRF | Repository URLs must be `https://github.com` or `gitlab.com`; provider calls use fixed API hosts |
| Rate limits | nginx per IP + DRF per user/IP + per endpoint (login, signup, reset, contact, scan) in Redis |
| Bots | Cloudflare Turnstile on signup/contact (and login after failures) + a honeypot field |
| Secrets | Only from env vars; `.env` ignored by git; gitleaks in CI; OAuth/2FA secrets encrypted with rotatable keys |
| Errors | Users get a short message + request id; the stack trace goes to logs only |
| Audit | Every sensitive action is written to the audit log with actor, IP and request id |
| Privacy | Download my data and delete my account in Settings; retention job for scanned code |

OWASP Top 10 (2021) coverage: A01 roles + RLS + object checks; A02 Argon2, TLS,
encrypted tokens; A03 ORM + serializers; A04 review-before-apply design, rate
limits; A05 secure defaults, `check --deploy` in CI; A06 Dependabot, pip-audit,
npm audit; A07 lockout, 2FA, captcha; A08 signed webhooks, pinned deps, image
built in CI; A09 audit log, JSON logs, alerts; A10 SSRF allow-list.

## Reliability

* **Timeouts** everywhere: gunicorn 30s, nginx 35s, Postgres statement 15s, every outbound HTTP call.
* **Retries with exponential backoff + jitter** for outbound calls and Celery tasks (email: 2s → 300s, 5 tries).
* **Circuit breakers** (shared in Redis) for Ollama and Turnstile: after repeated failures we stop calling
  for a cooldown instead of making users wait.
* **Idempotency keys**: `Idempotency-Key` on scans, reviews and scan jobs. Repeats return the saved answer;
  concurrent duplicates get 409. The UI sends a fresh key per click.
* **Race conditions**: unique constraints + `IntegrityError` handling (slugs, idempotency keys, signups),
  `select_for_update` when claiming jobs and rotating keys.
* **Health checks**: `/health/` (alive) and `/ready/` (database, cache, migrations) for the load balancer and uptime monitor.
* **Memory**: gunicorn and Celery workers recycle after N requests/tasks to cap any slow leak.

## Performance

See [PERFORMANCE.md](PERFORMANCE.md) for measured before/after numbers.
Short version: no N+1 queries (every list is a fixed number of queries), every
list is paginated, only needed columns are selected, dashboards are cached in
Redis with version-based invalidation, static files are Brotli-compressed with
year-long immutable caching for the CDN, each page is its own JS chunk, long
lists are virtualized, search is debounced, and fonts are self-hosted with only
the weights we use.

## Observability

* JSON logs with request id on every line; slow requests (>800 ms) logged as warnings.
* Real user monitoring: the browser sends Core Web Vitals and JS errors to `/api/v1/rum/`.
* Optional Sentry (`SENTRY_DSN`) and OpenTelemetry tracing (`OTEL_EXPORTER_OTLP_ENDPOINT`) for
  distributed tracing across Django, Postgres, HTTP calls and Celery.
* `/metrics/` in Prometheus format (needs `METRICS_TOKEN`).
* Uptime: a GitHub Action pings `/ready/` every 15 minutes and opens an "outage" issue on failure.

## API

Versioned under `/api/v1/`. Docs: `/api/docs/` (Swagger) and `/api/redoc/`.
Errors always look like `{"status": "error", "code": "...", "message": "...", "request_id": "..."}`.
Lists always look like `{"page", "page_size", "total", "pages", "has_next", "items"}`.

## Choices we didn't make (yet)

* **WebSockets**: not needed. Streaming uses Server-Sent Events; job status uses polling with cache.
* **SMS / push**: B2B security tools live in email and Slack; we send email alerts for critical findings.
* **Kubernetes**: Docker + a load balancer is enough until traffic proves otherwise.
