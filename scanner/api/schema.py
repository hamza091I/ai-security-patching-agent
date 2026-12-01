"""OpenAPI docs generator that reads each view's `serializer_class` (its input form)."""
import re

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from drf_spectacular.openapi import AutoSchema


class DocsSchema(AutoSchema):
    def _get_serializer(self):
        form = getattr(self.view, "serializer_class", None)
        return form() if form else None

    def _get_response_bodies(self, direction="response"):
        # Responses are plain JSON objects; we document the request forms precisely.
        return {"200": {"content": {"application/json": {"schema": {"type": "object"}}}, "description": "OK"}}

    def get_operation_id(self):
        # Unique, readable ids: GET /api/v1/scans/{scan_id}/ -> get_scans_by_scan_id
        parts = [p for p in self.path.removeprefix("/api/v1/").strip("/").split("/") if p]
        words = [f"by_{p[1:-1]}" if p.startswith("{") else p for p in parts]
        return re.sub(r"[^a-z0-9_]", "_", f"{self.method.lower()}_{'_'.join(words)}")


class APIKeyScheme(OpenApiAuthenticationExtension):
    """Shows workspace API keys as a Bearer token in the docs."""
    target_class = "scanner.authentication.WorkspaceAPIKeyAuthentication"
    name = "workspaceApiKey"

    def get_security_definition(self, auto_schema):
        return {"type": "http", "scheme": "bearer", "description": "Workspace API key, starts with sa_"}
