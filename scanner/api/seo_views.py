"""robots.txt and sitemap.xml, so search engines index the public pages only."""
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.cache import cache_page

PUBLIC_PAGES = ["/", "/about", "/contact", "/signup", "/login", "/terms", "/privacy"]


@cache_page(60 * 60)
def robots(request):
    lines = ["User-agent: *", "Disallow: /app", "Disallow: /api/", "Disallow: /admin/", "Disallow: /check-email",
             "Disallow: /reset-password", "Disallow: /verify-email", "Allow: /",
             f"Sitemap: {settings.PUBLIC_BASE_URL}/sitemap.xml"]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


@cache_page(60 * 60)
def sitemap(request):
    urls = "".join(f"<url><loc>{settings.PUBLIC_BASE_URL}{path}</loc></url>" for path in PUBLIC_PAGES)
    body = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
    return HttpResponse(body, content_type="application/xml")
