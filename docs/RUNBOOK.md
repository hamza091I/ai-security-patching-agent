# Runbook: run, deploy, roll back, recover

## Run it locally

```bash
cp .env.example .env          # set DJANGO_DEBUG=1, DJANGO_SECRET_KEY, POSTGRES_PASSWORD
docker compose up -d --build  # Postgres, Redis, 2 app instances, nginx, worker, backups
open http://localhost
```

Without Docker: run Postgres 16 (with pgvector) and Redis yourself, then
`pip install -r requirements-dev.txt`, `python manage.py migrate`,
`python manage.py load_knowledge`, `python manage.py runserver`, and in
`frontend/`: `npm ci && npm run dev`.

## Deploy (Render + Cloudflare)

First time? Follow the click-by-click guide: [GO_LIVE.md](GO_LIVE.md).

1. Render: "New > Blueprint", pick this repo. `render.yaml` creates the web app (2 instances),
   the worker, Postgres and Redis in Frankfurt. Fill the `sync: false` secrets.
2. Domain: buy it (e.g. `tarmeem.app`), add it to Cloudflare, point DNS to Render with the proxy on (orange cloud).
3. Cloudflare settings: SSL "Full (strict)", Always Use HTTPS, HSTS, Bot Fight Mode, WAF managed rules,
   a cache rule "cache everything" for `/static/assets/*`, Turnstile site for the domain.
4. Set `PUBLIC_BASE_URL=https://tarmeem.app` and add the domain to `DJANGO_ALLOWED_HOSTS`.
5. GitHub: add secrets `RENDER_DEPLOY_HOOK_URL`, `RENDER_API_KEY`, `RENDER_SERVICE_ID` and the
   variable `PUBLIC_URL`. From then on every green merge to `main` deploys itself.

## Roll back

* Automatic: the deploy workflow smoke-tests `/ready/` and rolls back to the previous live deploy if it fails.
* Manual: Render dashboard > tarmeem-web > Deploys > pick the last good one > "Rollback".
* Database migrations are additive in this project; if a migration must be undone:
  `python manage.py migrate scanner <previous_migration>` (check the reverse SQL first).

## Backups and disaster recovery

* Render Postgres keeps daily backups with point-in-time recovery (paid plans).
* The `backup` service in docker-compose writes a verified `pg_dump` every 24h to `./backups`,
  keeps 14 days. Copy that folder off the machine (e.g. Cloudflare R2) for real disaster recovery.
* Restore: `./ops/restore.sh backups/tarmeem-<date>.dump` (stops the app, restores, starts it).
* Targets: lose at most 24h of data (RPO), back up within 1 hour (RTO). Test a restore every month.

## When something is wrong

| Symptom | Look at |
|---|---|
| Uptime issue opened | Render logs for tarmeem-web; `/ready/` tells you if DB, cache or migrations are the problem |
| Users see "Something broke on our side" | Search the logs for the `request_id` they were shown |
| Slow pages | `slow_request` log lines, `Server-Timing` header, Sentry/OTel traces if enabled |
| Scans stuck in "queued" | Is `tarmeem-worker` running? Stuck jobs are re-queued every 2 minutes automatically |
| Emails not arriving | `EMAIL_HOST_PASSWORD` must be a Gmail App Password; check worker logs for `send_email_task` |
| 429 errors | Rate limits working; raise rates in `core_project/settings/api.py` if legitimate |

## Load test

```bash
docker run --rm -i --network host -e BASE=http://127.0.0.1 grafana/k6 run - < ops/loadtest/smoke.js
```
