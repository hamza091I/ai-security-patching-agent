from django.apps import AppConfig


class ScannerConfig(AppConfig):
    name = "scanner"

    def ready(self):
        from scanner.api import schema  # noqa: F401 (registers the API key docs extension)
