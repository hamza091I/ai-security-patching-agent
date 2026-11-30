# Tarmeem hosting decision

## Decision

Tarmeem will target Render as the first external deployment provider. The project already uses Docker, Django, PostgreSQL, Redis-compatible queues, and a separate scan-job worker. Render maps these directly to a public web service, background worker, managed Postgres database, and Key Value instance. This keeps operations simpler than managing a VM while preserving a production-shaped multi-service architecture.

## Evidence from official documentation

- Render's multi-service architecture supports a React/static frontend, Django backend, managed PostgreSQL, private networking, and environment-variable connections between services: https://render.com/docs/multi-service-architecture
- Render Blueprints support `web`, `worker`, `keyvalue`, and Postgres resources in one YAML declaration. They support generated secrets, database references, service references, and Key Value `connectionString`: https://render.com/docs/blueprint-spec
- Render Key Value is Redis-compatible and intended for caching and job queues. Its documentation recommends the `noeviction` policy for queues and same-region private connections: https://render.com/docs/key-value
- Render's Django deployment guidance covers production Django deployment, database configuration, and static-file serving: https://render.com/docs/deploy-django
- Render web services receive a public `onrender.com` URL and support custom domains; services should bind to `0.0.0.0` and the `PORT` environment variable: https://render.com/docs/multi-service-architecture

## Chosen topology

- `tarmeem-web`: Docker web service, public HTTPS URL, Gunicorn, migrations during pre-deploy.
- `tarmeem-worker`: Docker background worker, private, scan queue processing.
- `tarmeem-db`: Render Postgres in the same region.
- `tarmeem-redis`: Render Key Value in the same region, `noeviction` for job-queue safety.

## Required user-provided values before first deploy

- Render account and repository access.
- Gmail SMTP credentials or another production mail provider.
- Google OAuth client ID/secret if Google sign-in is enabled.
- GitHub/GitLab OAuth credentials if repository integrations are enabled.
- A production domain is optional; Render supplies an HTTPS subdomain automatically.
