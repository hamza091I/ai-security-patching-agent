# syntax=docker/dockerfile:1.7
# Stage 1: build the React app.
FROM node:25-bookworm-slim AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json frontend/.npmrc ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# Stage 2: the TypeScript compiler used to syntax-check JS/TS patches.
FROM node:25-bookworm-slim AS jstools
WORKDIR /tools
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund

# Stage 3: the app. Only Python, the node binary and the built files go in.
FROM python:3.13-slim AS app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PORT=8000
WORKDIR /app
RUN addgroup --system app && adduser --system --ingroup app --home /app app
COPY --from=jstools /usr/local/bin/node /usr/local/bin/node
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY --chown=app:app . .
COPY --from=jstools --chown=app:app /tools/node_modules ./node_modules
COPY --from=web --chown=app:app /web/dist ./frontend/dist
# collectstatic needs settings, not real secrets.
RUN DJANGO_SECRET_KEY=build-only-$(date +%s)-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx \
    DATABASE_URL=postgres://build@localhost/build python manage.py collectstatic --noinput \
    && chown -R app:app /app/staticfiles
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD python -c "import os,urllib.request;urllib.request.urlopen(f'http://127.0.0.1:{os.getenv(\"PORT\",\"8000\")}/health/',timeout=3)"
# --timeout kills stuck requests, --max-requests recycles workers to cap any memory leak.
CMD ["sh", "-c", "gunicorn core_project.wsgi:application --bind 0.0.0.0:${PORT} --workers ${WEB_CONCURRENCY:-3} --threads 4 --timeout 30 --graceful-timeout 20 --keep-alive 5 --max-requests 1000 --max-requests-jitter 100 --access-logfile - --error-logfile -"]
