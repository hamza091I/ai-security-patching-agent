"""Serve the React app's index.html for every page route (the app does its own routing)."""
from functools import lru_cache

from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import ensure_csrf_cookie

FALLBACK = """<!doctype html><meta charset="utf-8"><title>Tarmeem</title>
<p style="font-family:sans-serif">The web app isn't built yet. Run <code>npm run build</code> in <code>frontend/</code>.</p>"""


def _read_index():
    path = settings.FRONTEND_DIST / "index.html"
    return path.read_text(encoding="utf-8") if path.exists() else FALLBACK


@lru_cache(maxsize=1)
def _cached_index():
    return _read_index()  # production: the file only changes on deploy, which restarts the process


@ensure_csrf_cookie
def spa(request, *args, **kwargs):
    html = _read_index() if settings.DEBUG else _cached_index()  # dev: pick up every rebuild
    # Link previews (WhatsApp, LinkedIn) need absolute URLs, which depend on the domain.
    html = html.replace("%PUBLIC_BASE_URL%", settings.PUBLIC_BASE_URL)
    response = HttpResponse(html, content_type="text/html; charset=utf-8")
    response["Cache-Control"] = "no-cache"  # always revalidate; the hashed assets are what get cached
    return response
