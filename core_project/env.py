"""Tiny helpers for reading settings from environment variables."""
import os

from django.core.exceptions import ImproperlyConfigured

TRUE_WORDS = {"1", "true", "yes", "on"}


def env(name, default=""):
    return os.getenv(name, default).strip()


def env_bool(name, default=False):
    value = os.getenv(name)
    return default if value is None else value.strip().lower() in TRUE_WORDS


def env_int(name, default):
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError) as exc:
        raise ImproperlyConfigured(f"{name} must be a whole number") from exc


def env_list(name, default=""):
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


def required(name):
    value = env(name)
    if not value:
        raise ImproperlyConfigured(f"{name} is not set. Copy .env.example to .env and fill it in.")
    return value
