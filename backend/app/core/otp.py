"""OTP generation and verification for email verification flows.

Primary store: Redis (key `otp:email:{user_id}`, TTL 10 minutes).
Fallback: in-process dict (tests / Redis-down). Codes are single-use.
"""
from __future__ import annotations

import secrets
from typing import Optional

OTP_TTL_SECONDS = 600
OTP_LENGTH = 6

_fallback_store: dict[str, str] = {}


def generate_otp(length: int = OTP_LENGTH) -> str:
    upper = 10 ** length
    return f"{secrets.randbelow(upper):0{length}d}"


def _key(purpose: str, user_id: int) -> str:
    return f"otp:{purpose}:{user_id}"


def store_otp(user_id: int, code: str, *, purpose: str = "email", ttl: int = OTP_TTL_SECONDS) -> None:
    key = _key(purpose, user_id)
    try:
        from app.core.redis import cache_set
        cache_set(key, code, ttl)
    except Exception:
        _fallback_store[key] = code


def verify_otp(user_id: int, code: str, *, purpose: str = "email", consume: bool = True) -> bool:
    key = _key(purpose, user_id)
    stored: Optional[str] = None
    try:
        from app.core.redis import cache_get, cache_delete
        stored = cache_get(key)
        if stored is not None and consume and secrets.compare_digest(stored, code):
            cache_delete(key)
            return True
        if stored is not None:
            return secrets.compare_digest(stored, code)
    except Exception:
        pass

    stored = _fallback_store.get(key)
    if stored is None:
        return False
    ok = secrets.compare_digest(stored, code)
    if ok and consume:
        _fallback_store.pop(key, None)
    return ok


def clear_otp(user_id: int, *, purpose: str = "email") -> None:
    key = _key(purpose, user_id)
    try:
        from app.core.redis import cache_delete
        cache_delete(key)
    except Exception:
        pass
    _fallback_store.pop(key, None)
