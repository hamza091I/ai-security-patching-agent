"""Entry point for gunicorn."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core_project.settings")

application = get_wsgi_application()

from core_project import observability  # noqa: E402

observability.start("tarmeem-web")
