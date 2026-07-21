import time
from collections import defaultdict
from fastapi import HTTPException, Request
from functools import wraps
from app.core.redis import get_redis

_attempts: dict = defaultdict(list)


def rate_limit(max_attempts: int = 5, window_seconds: int = 60, use_redis: bool = True):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            request = None
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break
            if not request:
                for _, v in kwargs.items():
                    if isinstance(v, Request):
                        request = v
                        break
            client_ip = request.client.host if request and request.client else "unknown"
            key = f"rl:{client_ip}:{func.__name__}"

            if use_redis:
                try:
                    r = get_redis()
                    now = int(time.time())
                    window_start = now - window_seconds
                    r.zremrangebyscore(key, 0, window_start)
                    count = r.zcard(key)
                    if count >= max_attempts:
                        raise HTTPException(status_code=429, detail="Too many requests. Please try again later.")
                    r.zadd(key, {str(now): now})
                    r.expire(key, window_seconds)
                    return func(*args, **kwargs)
                except HTTPException:
                    raise
                except Exception:
                    pass

            key = f"{client_ip}:{func.__name__}"
            now = time.time()
            _attempts[key] = [t for t in _attempts[key] if now - t < window_seconds]
            if len(_attempts[key]) >= max_attempts:
                raise HTTPException(status_code=429, detail="Too many requests. Please try again later.")
            _attempts[key].append(now)
            return func(*args, **kwargs)
        return wrapper
    return decorator
