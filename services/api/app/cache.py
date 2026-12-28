from __future__ import annotations

import json
from typing import Any

import redis

from app.config import get_settings

_client: redis.Redis | None = None


def get_redis() -> redis.Redis | None:
    global _client
    if _client is not None:
        return _client
    try:
        client = redis.Redis.from_url(get_settings().redis_url, decode_responses=True)
        client.ping()
        _client = client
        return _client
    except Exception:
        return None


def cache_get(key: str) -> Any | None:
    client = get_redis()
    if not client:
        return None
    raw = client.get(key)
    return json.loads(raw) if raw else None


def cache_set(key: str, value: Any, ttl: int = 120) -> None:
    client = get_redis()
    if not client:
        return
    client.setex(key, ttl, json.dumps(value, ensure_ascii=False))
