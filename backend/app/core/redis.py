import json
from typing import Any, Optional, Callable
import redis as sync_redis
from app.core.config import settings

_redis_client: Optional[sync_redis.Redis] = None

def get_redis() -> sync_redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = sync_redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis_client

def cache_get(key: str) -> Optional[str]:
    r = get_redis()
    return r.get(key)

def cache_set(key: str, value: str, ttl: int = 300):
    r = get_redis()
    r.setex(key, ttl, value)

def cache_delete(key: str):
    r = get_redis()
    r.delete(key)

def cache_get_or_set(key: str, fn: Callable[[], Any], ttl: int = 300) -> Any:
    cached = cache_get(key)
    if cached:
        try:
            return json.loads(cached)
        except json.JSONDecodeError:
            pass
    value = fn()
    cache_set(key, json.dumps(value), ttl)
    return value

def cache_invalidate_pattern(pattern: str):
    r = get_redis()
    for key in r.scan_iter(match=pattern):
        r.delete(key)
