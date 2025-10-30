# core/utils/search_utils.py
from __future__ import annotations

import re
from django.core.cache import cache
from django.conf import settings

QUERY_SAFE_RE = re.compile(r"[^\w\s\-\.,@'/&\(\)\+\*]")  # strip weirds, keep common search chars

RATE_LIMIT_PER_MINUTE = getattr(settings, "SEARCH_RATE_LIMIT_PER_MINUTE", 60)
RATE_LIMIT_WINDOW = 60  # seconds
RATE_LIMIT_KEY = "search:rate:{ip}"

def sanitize_query(q: str) -> str:
    q = (q or "").strip()
    q = QUERY_SAFE_RE.sub(" ", q)
    q = re.sub(r"\s+", " ", q)
    return q[:200]  # cap length

def rate_limited(key: str) -> bool:
    """
    naive per-minute counter. Production: swap to Redis rate limit (lua script) if needed.
    """
    cur = cache.get(key)
    if cur is None:
        cache.set(key, 1, RATE_LIMIT_WINDOW)
        return False
    if cur >= RATE_LIMIT_PER_MINUTE:
        return True
    cache.incr(key)
    return False
