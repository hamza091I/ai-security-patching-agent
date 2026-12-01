"""Retries with exponential backoff, and a circuit breaker.

Use these around anything that talks to another server (Ollama, GitHub,
Turnstile, SMTP). If a service keeps failing, the breaker "opens" and we stop
calling it for a while instead of making every user wait for timeouts.
The breaker state lives in the shared cache, so all app instances agree.
"""
import logging
import random
import time
from functools import wraps

from django.core.cache import cache

logger = logging.getLogger("tarmeem")


class CircuitOpen(RuntimeError):
    """The service failed too often recently; we are not calling it right now."""


def backoff_delays(attempts, base=0.3, cap=5.0):
    """0.3s, 0.6s, 1.2s ... with jitter so many clients don't retry in sync."""
    for attempt in range(attempts):
        yield min(cap, base * (2 ** attempt)) * random.uniform(0.5, 1.0)


def retry(attempts=3, retry_on=(Exception,), base=0.3):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            for delay in [0.0, *backoff_delays(attempts - 1, base)]:
                if delay:
                    time.sleep(delay)
                try:
                    return func(*args, **kwargs)
                except retry_on as exc:
                    last_error = exc
                    logger.warning("retrying_call", extra={"call": func.__name__, "error": type(exc).__name__})
            raise last_error
        return wrapper
    return decorator


class CircuitBreaker:
    def __init__(self, name, failure_limit=5, cooldown_seconds=60):
        self.name = name
        self.failure_limit = failure_limit
        self.cooldown_seconds = cooldown_seconds

    @property
    def _failures_key(self):
        return f"breaker:{self.name}:failures"

    @property
    def _open_key(self):
        return f"breaker:{self.name}:open"

    def is_open(self):
        return bool(cache.get(self._open_key))

    def call(self, func, *args, **kwargs):
        if self.is_open():
            raise CircuitOpen(f"{self.name} is cooling down after repeated failures")
        try:
            result = func(*args, **kwargs)
        except Exception:
            failures = cache.get(self._failures_key, 0) + 1
            cache.set(self._failures_key, failures, self.cooldown_seconds)
            if failures >= self.failure_limit:
                cache.set(self._open_key, True, self.cooldown_seconds)
                logger.error("circuit_opened", extra={"service": self.name})
            raise
        cache.delete(self._failures_key)
        return result
