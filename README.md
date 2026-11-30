# Tarmeem

A product-facing security platform with a Django API, a React + TypeScript frontend, Python AST and Bandit engines, JavaScript/TypeScript rules, IaC/Docker analysis, conservative patch proposals, benchmark evaluation, and durable scan history.

The React application lives in `frontend/` and is served same-origin by Django after the Docker build. Its primary routes are `/login`, `/signup`, `/app`, `/app/scan`, and `/about`.

```bash
cd frontend
npm install
npm run dev
npm run typecheck
npm run build
```

`render.yaml` describes the recommended external deployment topology: a public Docker web service, a scan worker, managed Postgres, and a Redis-compatible Key Value queue. SMTP and OAuth values remain dashboard secrets. The provider decision and official references are recorded in [`docs/HOSTING_RESEARCH.md`](docs/HOSTING_RESEARCH.md).

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py test
python scanner/evaluator.py
python manage.py runserver
```

The evaluation pipeline can also be run directly with:

```bash
python scanner/evaluation/benchmark_runner.py
```

It runs the positive and negative benchmark files through the real combined
scanner (`full_security_scan`) and reports TP, TN, FP, FN, precision, recall,
F1-score, accuracy, and the failed benchmark cases.

## APIs

- `POST /api/scan/` — scan, normalize, save history, and return a validated patch proposal.
- `POST /api/compare/` — compare AST/Bandit/JavaScript engine outputs without saving a scan.
- `GET /api/history/` — latest saved scans and finding counts.

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/scan/ -H 'Content-Type: application/json' -d '{"filename":"sample.py","code":"value = eval(user_input)"}'
```

All findings include engine, language, CWE, rule, severity, confidence, risk score, line range, evidence, recommendation, and validation fields. The scan response also includes `rag.findings`: retrieval from the single `scanner.rag` facade. The deterministic token-overlap store is the default; an optional Chroma/SentenceTransformer adapter uses the same `search`, `lookup`, and `count` contract and falls back to deterministic retrieval if its packages are unavailable.

Ollama is optional and runs only after retrieval when `use_llm=true` is sent or `ENABLE_LLM_SCAN=1`. Its prompt treats submitted code and retrieved context as untrusted data, and its JSON is schema-checked before being returned as `llm_advisory`; deterministic scanner findings remain authoritative. Install `requirements-optional.txt` before selecting `RAG_BACKEND=chroma`.

Patches are proposals only; this project does not execute submitted code, auto-apply patches, auto-commit, or auto-push to GitHub/GitLab. The Assistant API keeps `approval_decision` separate from `regression_status` and `regression_result`. An approval does not mean a regression passed, and even a passed proposal still requires an explicit apply operation outside this API.

## Phase 2 SaaS workflow

The merged SaaS foundation supports SQLite for local work and PostgreSQL through `DATABASE_URL` for deployment. The dashboard now exposes workspace-scoped Projects, Findings workflow, and Reports sections.

```text
GET/POST /api/v1/projects/
GET      /api/v1/findings/?status=OPEN
PATCH    /api/v1/findings/<id>/
GET/POST /api/v1/api-keys/
POST     /api/v1/api-keys/<prefix>/revoke/
GET      /api/v1/reports/export/?type=json|csv|sarif
```

API keys are created once and stored as SHA-256 digests. CI clients can authenticate with `Authorization: Bearer sa_...`. SARIF output is suitable for a later GitHub Code Scanning integration. See `docs/PHASE2_RELEASE_NOTES.md` for the complete contract and boundaries.

## Phase 3 durable scan jobs

The SaaS workflow now supports durable scan jobs. Create a job with `POST /api/v1/scan-jobs/`; the API returns `202 Accepted` and a job ID. Poll `GET /api/v1/scan-jobs/<id>/` for progress and the final result. Use an `Idempotency-Key` header when a client may retry the request.

```bash
python manage.py process_scan_jobs --limit 10
```

Run the worker in a separate process during local development. It persists the final scan, findings, patch proposal, and engine breakdown. The dashboard uses this job API and polls progress instead of waiting for the scanner in the request. `MAX_SCAN_BYTES` defaults to 1 MB and can be changed in `.env`. See `docs/PHASE3_RELEASE_NOTES.md` for the full contract.

## Phase 4 reliability and hardening

Phase 4 adds tenant request context, structured request logging, ScanJob heartbeat and retry metadata, stale-job recovery, failed-job requeue, and elapsed-time timeout guards. The worker can be run with:

```bash
python manage.py process_scan_jobs --limit 10 --recover-stale --retry-failed
```

Configuration is available in `.env.example` through `SCAN_JOB_TIMEOUT_SECONDS`, `SCAN_JOB_MAX_RETRIES`, `SCAN_JOB_STALE_SECONDS`, and `LOG_LEVEL`. A non-root Docker application baseline is provided in `Dockerfile` and `docker-compose.yml`. Pull requests are checked by `.github/workflows/quality.yml` for Django checks, migration drift, tests, and Bandit. See `docs/PHASE4_RELEASE_NOTES.md` for boundaries and verification.

## Phase 5 repository integration foundation

Phase 5 adds workspace-scoped GitHub/GitLab integration records, automatic repository-to-project linking, signed webhook ingestion, and auditable Push, Pull Request, and Merge Request events:

```text
GET/POST /api/v1/integrations/
POST     /api/v1/webhooks/<provider>/<integration_id>/
```

GitLab webhook tokens are stored only as SHA-256 digests. GitHub signatures use `GITHUB_WEBHOOK_SECRET`. OAuth, provider API token exchange, remote repository checkout, and automatic ScanJob creation require registered provider App credentials; see `docs/PHASE5_RELEASE_NOTES.md`.

## Phase 5 complete feedback loop
Every repository event now runs end to end: webhook → verified delivery → archive download → one durable ScanJob per source file → scan and patch proposal → aggregated SARIF, pull/merge-request comment, commit status and merge gate.

```bash
# Window 1: web application
python manage.py runserver

# Window 2: scan jobs + result publishing
while true; do
  python manage.py process_scan_jobs --limit 10 --recover-stale --retry-failed
  python manage.py publish_repository_results --limit 20
  sleep 5
done

# Window 3: webhook commits
while true; do
  python manage.py process_repository_events --limit 20
  sleep 3
done
```

What is published after the last file of an event finishes:

- **SARIF 2.1.0** upload to GitHub Code Scanning (`PROVIDER_SARIF_UPLOAD=1`). GitLab receives an explicit "publish as CI security artifact" response instead of a fake upload.
- **Comment** on the pull request / merge request, or on the commit for a plain push without an open PR.
- **Commit status** `ai-security-patching-agent/security` with `success` or `failure`.
- **Merge blocking:** add that status as a *required status check* in branch protection. A CRITICAL/HIGH finding (configurable with `MERGE_BLOCK_SEVERITIES`) makes the status fail, so the provider refuses the merge.

Delivery history and manual retry:

```text
GET  /api/v1/integrations/<integration_id>/events/
POST /api/v1/integrations/<integration_id>/events/<event_id>/publish/
POST /api/v1/integrations/<integration_id>/sync/
```

Each delivery records attempts, last error, scan job count, and the publish result (SARIF URL, comment target, status state). The dashboard exposes the webhook URL, delivery history, and a *Publish results* button per event.

Provider setup notes:

- Register the GitHub App/OAuth App callback as `GITHUB_CALLBACK_URL` and set `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET` in `.env`.
- Webhooks need a public HTTPS URL; `127.0.0.1` is not reachable from GitHub/GitLab. Use a deployed domain, ngrok, or Cloudflare Tunnel, then point the webhook at `/api/v1/webhooks/<provider>/<integration_id>/`.
- Set `PUBLIC_BASE_URL` to that public origin so commit statuses link back to the dashboard.
- GitLab access tokens expire after two hours; the stored refresh token is rotated automatically before provider calls.
- For Docker: `docker compose up --build` starts PostgreSQL, Gunicorn, and the worker loop (scan jobs, repository events, publishing).

## Scope status

The current implementation has the complete baseline workflow and 100 taxonomy slots, with benchmark-backed rules and metrics, plus a complete GitHub/GitLab feedback loop (OAuth with token refresh, remote scans, SARIF, comments, commit statuses, merge gate, and delivery history). Production hardening still requires deeper rule coverage, a durable queue (Redis/Celery), billing, monitoring, and broader regression data.

## SaaS completion pack
The project includes email verification, password reset contracts, login throttling, API-key rotation, paginated findings, team invitations, usage tracking, an OpenAPI contract at `/api/openapi.json`, an approval-gated patch assistant, optional Celery/Redis task wrappers, extended secret/dependency/IaC/container scanners, and a bounded external-scanner runner. See `docs/SAAS_COMPLETION_PACK.md`.

Stripe billing, enterprise SSO/SAML, real mail delivery, kernel-level network isolation, and production backups require external credentials/infrastructure; the release exposes contracts and safe local fallbacks rather than pretending those services are configured.


## Deep patch proposals and benchmark dataset

The scan response includes `patched_code`, `patch.changes`, and `patch.validation`. The deterministic patch engine in `scanner/core/patcher.py` covers the first 25 catalog patterns and returns a concrete secure-code proposal when a pattern matches. The Dashboard renders both the proposed code and the per-CWE secure recommendation list.

`benchmark-catalog-v1.json` and `vulnerabilities_dataset.json` contain 500 regression fixture records across the 100 taxonomy categories. The catalog preserves the original cases and adds clearly marked deterministic fixture variants for scale testing; variants are not claimed as additional unique CWEs. The negative benchmark contains a four-case calibration set (`NEG-CAL-021` through `NEG-CAL-024`) intentionally kept as ambiguous negatives so evaluation exposes four known false positives rather than reporting a misleading perfect score.
