"""Serve the React app's index.html for every page route (the app does its own routing)."""
from functools import lru_cache

from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import ensure_csrf_cookie

FALLBACK = """<!doctype html><meta charset="utf-8"><title>Tarmeem</title>
<p style="font-family:sans-serif">The web app isn't built yet. Run <code>npm run build</code> in <code>frontend/</code>.</p>"""


@lru_cache(maxsize=1)
def _index_html():
    path = settings.FRONTEND_DIST / "index.html"
    return path.read_text(encoding="utf-8") if path.exists() else FALLBACK


@ensure_csrf_cookie
def spa(request, *args, **kwargs):
    html = FALLBACK if settings.DEBUG and not (settings.FRONTEND_DIST / "index.html").exists() else _index_html()
    response = HttpResponse(html, content_type="text/html; charset=utf-8")
    response["Cache-Control"] = "no-cache"  # always revalidate; the hashed assets are what get cached
    return response
