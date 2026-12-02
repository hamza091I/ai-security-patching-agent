# Tarmeem

Tarmeem ("repair" in Arabic) finds security bugs in Python, JavaScript,
TypeScript and infrastructure files, explains them in plain words, and hands
you a patch that a person approves before it ships.

* **6 engines, 144 rules, 100 vulnerability types**: Python AST, Bandit, JS/TS rules, a pattern catalog, IaC/Docker checks and a secrets scanner.
* **A fix for every finding**: your exact line rewritten when possible, otherwise the safe pattern for that CWE and language.
* **People stay in charge**: fixes wait in a review queue; approving re-scans the patched file.
* **Built for teams**: workspaces, roles, invites, API keys for CI, GitHub/GitLab integration with PR comments and SARIF, audit log.
* **English and Arabic**: the whole app, including right-to-left layout.
* **Production basics done properly**: Postgres with row level security, Redis caching and rate limits, background jobs, 2FA, SSO, CSP, backups, CI/CD with rollback.

## Quick start

```bash
cp .env.example .env   # set DJANGO_DEBUG=1, DJANGO_SECRET_KEY and POSTGRES_PASSWORD
docker compose up -d --build
```

Open http://localhost, create an account, name your workspace, and press **Scan code**.

## Docs

* [Architecture](docs/ARCHITECTURE.md): how it's built, security, reliability, data model
* [Go live](docs/GO_LIVE.md): put it online for free, step by step
* [Runbook](docs/RUNBOOK.md): run, deploy, roll back, back up, debug
* [Performance](docs/PERFORMANCE.md): measured before/after numbers
* API reference: `/api/docs/` on a running server
* House rules for contributors: [CLAUDE.md](CLAUDE.md)

## Tests

```bash
python manage.py test scanner            # 151 backend tests (needs Postgres + pgvector)
cd frontend && npm test && npm run build # unit tests and production build
```

## Contact

tarmeem.official@gmail.com
