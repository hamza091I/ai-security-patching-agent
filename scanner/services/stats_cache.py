"""Cache workspace dashboards in Redis and throw the cache away when data changes.

Each workspace has a version number. Cached entries include the version in
their key, so bumping the version makes every old entry unreachable at once.
"""
from django.core.cache import cache


def _version_key(org_id):
    return f"stats:v:{org_id}"


def version(org_id):
    return cache.get_or_set(_version_key(org_id), 1, None)


def bump(org_id):
    try:
        cache.incr(_version_key(org_id))
    except ValueError:
        cache.set(_version_key(org_id), 2, None)


def cached(org_id, name, build, seconds=60):
    key = f"stats:{org_id}:{version(org_id)}:{name}"
    value = cache.get(key)
    if value is None:
        value = build()
        cache.set(key, value, seconds)
    return value
