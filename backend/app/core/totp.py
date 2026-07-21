"""TOTP (RFC 6238) helpers for 2FA using pyotp."""
from __future__ import annotations

import pyotp
import qrcode
import io
import base64
from app.core.config import settings


def generate_totp_secret() -> str:
    return pyotp.random_base32()


def get_totp(secret: str) -> pyotp.TOTP:
    return pyotp.TOTP(secret)


def verify_totp(secret: str, code: str, valid_window: int = 1) -> bool:
    if not secret or not code:
        return False
    totp = get_totp(secret)
    return bool(totp.verify(code.replace(" ", ""), valid_window=valid_window))


def provisioning_uri(secret: str, email: str, issuer: str | None = None) -> str:
    totp = get_totp(secret)
    return totp.provisioning_uri(name=email, issuer_name=issuer or settings.APP_NAME)


def qr_code_data_url(uri: str) -> str:
    """Return a data:image/png;base64,... URL for the otpauth URI."""
    img = qrcode.make(uri)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"
