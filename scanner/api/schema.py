"""OpenAPI docs generator that reads each view's `serializer_class` (its input form)."""
from drf_spectacular.openapi import AutoSchema


class DocsSchema(AutoSchema):
    def _get_serializer(self):
        form = getattr(self.view, "serializer_class", None)
        return form() if form else None

    def _get_response_bodies(self, direction="response"):
        # Responses are plain JSON objects; we document the request forms precisely.
        return {"200": {"content": {"application/json": {"schema": {"type": "object"}}}, "description": "OK"}}
