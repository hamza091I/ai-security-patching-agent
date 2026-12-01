"""Make POST requests safe to retry.

The client sends `Idempotency-Key: <uuid>`. The first request runs and its
answer is saved for 24h. Repeats get the saved answer instead of doing the
work twice. If the first one is still running, repeats get 409 (try later).
"""
import hashlib
import json

from django.core.cache import cache
from rest_framework.response import Response

DAY = 60 * 60 * 24


def _keys(scope, raw_key, body):
    fingerprint = hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()[:16]
    base = f"idem:{scope}:{hashlib.sha256(raw_key.encode()).hexdigest()}"
    return base + ":done", base + ":lock", fingerprint


def run_once(request, scope, work):
    raw_key = (request.headers.get("Idempotency-Key") or "").strip()[:120]
    if not raw_key:
        return work()
    done_key, lock_key, fingerprint = _keys(scope, raw_key, request.data)
    saved = cache.get(done_key)
    if saved:
        if saved["fingerprint"] != fingerprint:
            return Response({"status": "error", "code": "idempotency_mismatch",
                             "message": "This Idempotency-Key was already used with a different request."}, status=422)
        response = Response(saved["data"], status=saved["status"])
        response["Idempotent-Replayed"] = "true"
        return response
    if not cache.add(lock_key, 1, 60):
        return Response({"status": "error", "code": "in_progress", "message": "The same request is still running."}, status=409)
    try:
        response = work()
        if response.status_code < 500:
            cache.set(done_key, {"fingerprint": fingerprint, "data": response.data, "status": response.status_code}, DAY)
        return response
    finally:
        cache.delete(lock_key)
