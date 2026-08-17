"""Sliding-window in-memory rate limiter.

Production deployments should swap this for Redis (a ``redis``-backed
implementation is trivial to drop in); this keeps the dev footprint zero-dep.
"""
import time
from collections import defaultdict, deque

from fastapi import HTTPException

from app.core.config import get_settings
from app.models.user import ROLE_AI_LIMITS

_WINDOW_SECONDS = 60.0
_hits: dict[str, deque[float]] = defaultdict(deque)


def check_rate_limit(user_id: int, role: str, key: str, limit_per_min: int | None = None) -> None:
    settings = get_settings()
    if not settings.RATE_LIMIT_ENABLED:
        return
    limit = limit_per_min or ROLE_AI_LIMITS.get(role, 30)
    now = time.monotonic()
    bucket = _hits[f"{user_id}:{key}"]
    while bucket and now - bucket[0] > _WINDOW_SECONDS:
        bucket.popleft()
    if len(bucket) >= limit:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded for role '{role}' ({limit} requests/min). "
            "Please wait or contact an administrator to raise your AI limits.",
        )
    bucket.append(now)
