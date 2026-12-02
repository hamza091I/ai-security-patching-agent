#!/bin/sh
# Starts the web app. On small hosts (one instance, no separate worker) it can also
# run database migrations and create a demo account first. Turn those on with env vars:
#   RUN_MIGRATIONS_ON_START=1      apply migrations and load the knowledge base
#   DEMO_EMAIL / DEMO_PASSWORD     create (or reset) a ready-to-use account
set -e
if [ "${RUN_MIGRATIONS_ON_START:-0}" = "1" ]; then
  python manage.py migrate --noinput
  python manage.py load_knowledge
fi
if [ -n "${DEMO_EMAIL:-}" ] && [ -n "${DEMO_PASSWORD:-}" ]; then
  # A bad demo password should not take the whole site down: warn and keep starting.
  python manage.py create_demo_account --email "$DEMO_EMAIL" --password "$DEMO_PASSWORD" \
    || echo "Demo account was not created. Fix DEMO_EMAIL / DEMO_PASSWORD (12+ characters) and redeploy."
fi
# --timeout kills stuck requests, --max-requests recycles workers to cap any slow memory leak.
exec gunicorn core_project.wsgi:application --bind "0.0.0.0:${PORT:-8000}" \
  --workers "${WEB_CONCURRENCY:-3}" --threads 4 --timeout 30 --graceful-timeout 20 --keep-alive 5 \
  --max-requests 1000 --max-requests-jitter 100 --access-logfile - --error-logfile -
