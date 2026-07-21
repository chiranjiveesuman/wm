import time
from collections import defaultdict
from fastapi import HTTPException, Request
from functools import wraps

_attempts: dict = defaultdict(list)

def rate_limit(max_attempts: int = 5, window_seconds: int = 60):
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
            key = f"{client_ip}:{func.__name__}"
            now = time.time()
            _attempts[key] = [t for t in _attempts[key] if now - t < window_seconds]
            if len(_attempts[key]) >= max_attempts:
                raise HTTPException(status_code=429, detail="Too many requests. Please try again later.")
            _attempts[key].append(now)
            return func(*args, **kwargs)
        return wrapper
    return decorator
