
FROM node:22-bookworm-slim AS node-runtime

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ENV PORT=10000
WORKDIR /app

COPY --from=node-runtime /usr/local/ /usr/local/

RUN addgroup --system app && adduser --system --ingroup app app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY package.json package-lock.json ./
RUN npm ci --omit=dev

COPY . .

RUN if [ -f frontend/package.json ]; then cd frontend && npm install --no-audit --no-fund && npm run build; fi

RUN python manage.py collectstatic --noinput 2>/dev/null || true \
    && chown -R app:app /app

USER app

EXPOSE 10000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('PORT', '10000') + '/health/', timeout=3)"

CMD ["sh", "-c", "gunicorn core_project.wsgi:application --bind 0.0.0.0:${PORT:-10000} --workers ${WEB_CONCURRENCY:-2} --access-logfile - --error-logfile -"]
