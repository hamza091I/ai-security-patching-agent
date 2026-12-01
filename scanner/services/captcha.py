"""Check a Cloudflare Turnstile token (our bot protection on public forms)."""
import logging

import requests
from django.conf import settings

from scanner.services.resilience import CircuitBreaker, CircuitOpen

logger = logging.getLogger("tarmeem")
VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
breaker = CircuitBreaker("turnstile", failure_limit=5, cooldown_seconds=60)


def captcha_enabled():
    return bool(settings.TURNSTILE_SECRET_KEY)


def captcha_passed(token, ip_address=None):
    """True when the token is valid, or when captcha is switched off (dev)."""
    if not captcha_enabled():
        return True
    if not token or len(token) > 2048:
        return False

    def ask_cloudflare():
        response = requests.post(VERIFY_URL, timeout=5, data={
            "secret": settings.TURNSTILE_SECRET_KEY, "response": token, "remoteip": ip_address or ""})
        response.raise_for_status()
        return response.json()

    try:
        return bool(breaker.call(ask_cloudflare).get("success"))
    except (requests.RequestException, CircuitOpen, ValueError):
        # Cloudflare is down. Fail closed: rate limits still apply, user can retry.
        logger.warning("captcha_check_unavailable")
        return False
