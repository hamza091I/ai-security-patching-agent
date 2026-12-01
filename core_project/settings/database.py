"""Postgres connection. There is no SQLite fallback on purpose."""
import dj_database_url

from core_project.env import env_bool, env_int, required

DATABASES = {
    "default": dj_database_url.parse(
        required("DATABASE_URL"),
        conn_max_age=env_int("DB_CONN_MAX_AGE", 60),
        conn_health_checks=True,
    )
}
if not DATABASES["default"]["ENGINE"].endswith("postgresql"):
    raise RuntimeError("DATABASE_URL must point at Postgres (postgres://...).")

DATABASES["default"].setdefault("OPTIONS", {})
# Kill runaway queries instead of letting them pile up and take the site down.
DATABASES["default"]["OPTIONS"]["options"] = f"-c statement_timeout={env_int('DB_STATEMENT_TIMEOUT_MS', 15000)}"
DATABASES["default"]["OPTIONS"]["connect_timeout"] = env_int("DB_CONNECT_TIMEOUT", 5)
if env_bool("DB_POOL", False):
    # psycopg's built-in pool. Use it when you are not behind pgbouncer.
    DATABASES["default"]["CONN_MAX_AGE"] = 0
    DATABASES["default"]["OPTIONS"]["pool"] = {"min_size": 2, "max_size": env_int("DB_POOL_MAX", 10), "timeout": 10}

# Row level security uses a per-connection setting. Keep it on unless you put a
# transaction-mode pgbouncer in front (then session settings leak between users).
ROW_LEVEL_SECURITY = env_bool("ROW_LEVEL_SECURITY", True)
