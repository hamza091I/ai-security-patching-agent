"""Email, scan limits, git providers, captcha and the AI helper."""
from core_project.env import env, env_bool, env_int, env_list

# Email. For Gmail: EMAIL_HOST=smtp.gmail.com, EMAIL_HOST_USER=tarmeem.official@gmail.com
# and EMAIL_HOST_PASSWORD=<a Google "App password", not the account password>.
EMAIL_BACKEND = env("EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend")
EMAIL_HOST = env("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = env_int("EMAIL_PORT", 587)
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
EMAIL_HOST_USER = env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
EMAIL_TIMEOUT = env_int("EMAIL_TIMEOUT", 10)
# Hosts that block SMTP (Render free plan): send through Brevo's HTTPS API instead.
BREVO_API_KEY = env("BREVO_API_KEY")
if BREVO_API_KEY:
    EMAIL_BACKEND = "scanner.services.brevo_email.BrevoEmailBackend"
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "Tarmeem <tarmeem.official@gmail.com>")
CONTACT_INBOX = env("CONTACT_INBOX", "tarmeem.official@gmail.com")

# Scanning
MAX_SCAN_BYTES = env_int("MAX_SCAN_BYTES", 1_000_000)
SCAN_JOB_TIMEOUT_SECONDS = env_int("SCAN_JOB_TIMEOUT_SECONDS", 300)
SCAN_JOB_MAX_RETRIES = env_int("SCAN_JOB_MAX_RETRIES", 2)
SCAN_JOB_STALE_SECONDS = env_int("SCAN_JOB_STALE_SECONDS", 900)
SCAN_RETENTION_DAYS = env_int("SCAN_RETENTION_DAYS", 180)
ENABLE_LLM_SCAN = env_bool("ENABLE_LLM_SCAN", False)
OLLAMA_BASE_URL = env("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = env("OLLAMA_MODEL", "llama3.2")
OLLAMA_TIMEOUT_SECONDS = env_int("OLLAMA_TIMEOUT_SECONDS", 30)

# Git providers (repo integrations + "Sign in with GitHub/Google")
GITHUB_CLIENT_ID = env("GITHUB_CLIENT_ID")
GITHUB_CLIENT_SECRET = env("GITHUB_CLIENT_SECRET")
GITHUB_CALLBACK_URL = env("GITHUB_CALLBACK_URL", "http://127.0.0.1:8000/api/v1/integrations/github/callback/")
GITLAB_CLIENT_ID = env("GITLAB_CLIENT_ID")
GITLAB_CLIENT_SECRET = env("GITLAB_CLIENT_SECRET")
GITLAB_CALLBACK_URL = env("GITLAB_CALLBACK_URL", "http://127.0.0.1:8000/api/v1/integrations/gitlab/callback/")
GOOGLE_CLIENT_ID = env("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = env("GOOGLE_CLIENT_SECRET")
GITHUB_WEBHOOK_SECRET = env("GITHUB_WEBHOOK_SECRET")
PROVIDER_HTTP_TIMEOUT_SECONDS = env_int("PROVIDER_HTTP_TIMEOUT_SECONDS", 15)
REMOTE_SCAN_MAX_FILES = env_int("REMOTE_SCAN_MAX_FILES", 500)
REMOTE_SCAN_MAX_FILE_BYTES = env_int("REMOTE_SCAN_MAX_FILE_BYTES", 1_000_000)
PROVIDER_PUBLISH_ENABLED = env_bool("PROVIDER_PUBLISH_ENABLED", True)
PROVIDER_SARIF_UPLOAD = env_bool("PROVIDER_SARIF_UPLOAD", True)
PROVIDER_MAX_PUBLISH_ATTEMPTS = env_int("PROVIDER_MAX_PUBLISH_ATTEMPTS", 3)
MERGE_BLOCK_SEVERITIES = {item.upper() for item in env_list("MERGE_BLOCK_SEVERITIES", "CRITICAL,HIGH")}

# Cloudflare Turnstile (bot protection). Leave empty in dev to skip the check.
TURNSTILE_SITE_KEY = env("TURNSTILE_SITE_KEY")
TURNSTILE_SECRET_KEY = env("TURNSTILE_SECRET_KEY")

# Health/metrics
METRICS_TOKEN = env("METRICS_TOKEN")
SLOW_REQUEST_MS = env_int("SLOW_REQUEST_MS", 800)

# Set to 1 only when the app sits behind nginx/Cloudflare, which overwrite these headers.
TRUST_PROXY_HEADERS = env_bool("TRUST_PROXY_HEADERS", False)
