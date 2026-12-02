"""Top-level routes: health checks, the versioned API, API docs, sign-in redirects, and the web app."""
from django.contrib import admin
from django.urls import include, path, re_path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

from scanner.api import health_views, seo_views, sso_views
from scanner.api.frontend_view import spa

urlpatterns = [
    path("robots.txt", seo_views.robots, name="robots"),
    path("sitemap.xml", seo_views.sitemap, name="sitemap"),
    path("health/", health_views.health, name="health"),
    path("ready/", health_views.ready, name="ready"),
    path("metrics/", health_views.metrics, name="metrics"),
    path("admin/", admin.site.urls),
    path("api/v1/", include("scanner.api.urls")),
    path("api/v1/auth/sso/<str:provider>/start/", sso_views.SSOStartView.as_view(), name="sso_start"),
    path("api/v1/auth/sso/<str:provider>/callback/", sso_views.SSOCallbackView.as_view(), name="sso_callback"),
    path("api/schema/", SpectacularAPIView.as_view(), name="api_schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="api_schema"), name="api_docs"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="api_schema"), name="api_redoc"),
    # Anything else that isn't an API or static file is a page in the React app.
    re_path(r"^(?!api/|static/|admin/).*$", spa, name="spa"),
]
