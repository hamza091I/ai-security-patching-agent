# House rules for this repo

Keep this app tidy enough that a beginner can open any file and get it.

## Where things go

Frontend (`frontend/src`):
- `pages/` — one file per screen (Login, Home, Scanner, ...).
- `components/` — shared building blocks used by more than one page.
- `data/` — everything that talks to the server: fetch helpers, query hooks, saving and loading.
- `hooks/` — small reusable React hooks that are not about data (debounce, caps lock, ...).
- `styles/` — CSS only.

Backend (`scanner`, `core_project`):
- `scanner/api/` — HTTP endpoints, one file per area (auth, scans, findings, ...).
- `scanner/models/` — database tables, one file per area.
- `scanner/services/` — the actual work (scanning, email, jobs, retries). Endpoints stay thin.
- `scanner/analysis/` — detection engines. `scanner/patching/` — fix proposals.
- `core_project/settings/` — config, split by topic.

## Rules

1. Every file does one job. If you need "and" to describe it, split it.
2. No file goes over 300 lines.
3. Before writing something new, search first. If it already exists, reuse or improve it.
4. Clean one folder at a time, and don't change how the app behaves while cleaning.
5. Name things the way a person would say them out loud: `send_welcome_email`, not `EmailDispatchHandlerFactory`.

## Must-keeps

- Never commit `.env` or any secret. Config comes from environment variables (see `.env.example`).
- Postgres only. No SQLite anywhere, including tests.
- Validate every input on the server, even if the frontend already checks it.
- Never show raw errors to users. Log them with the request id, return a friendly message.
- List endpoints are always paginated, and query only the columns they need.
- Run `python manage.py test` and `npm run build` (in `frontend/`) before pushing.
