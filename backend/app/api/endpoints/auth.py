from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from app.core.database import get_db
from app.core.config import settings
from app.core.security import (
    get_password_hash, verify_password, create_access_token, decode_token,
    get_current_user, require_role
)
from app.core.rate_limiter import rate_limit
from app.core.otp import generate_otp, store_otp, verify_otp
from app.core.totp import generate_totp_secret, verify_totp, provisioning_uri, qr_code_data_url
from app.core.events import publish_typed, EventType
from app.models.user import User
from app.models.session import UserSession, LoginHistory
from app.schemas.schemas import (
    LoginRequest, RegisterRequest, Token, UserResponse, UserUpdate,
    UserSessionResponse, LoginHistoryResponse
)
from app.services.email import (
    send_verification_email, send_password_reset_email, send_welcome_email, send_invite_email
)
from datetime import datetime, timedelta, timezone
import secrets
import uuid

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    password: str = Field(min_length=6)

class VerifyEmailRequest(BaseModel):
    token: str

class VerifyOtpRequest(BaseModel):
    email: EmailStr
    otp: str = Field(min_length=4, max_length=8)

class TwoFACodeRequest(BaseModel):
    code: str = Field(min_length=6, max_length=8)

class TwoFALoginRequest(BaseModel):
    temp_token: str
    code: str = Field(min_length=6, max_length=8)

class InviteCreateRequest(BaseModel):
    email: EmailStr
    name: str
    role: str = "user"
    phone: Optional[str] = None
    tenant_id: Optional[int] = None

class AcceptInviteRequest(BaseModel):
    token: str
    password: str = Field(min_length=6)
    name: Optional[str] = None


def _token_for_user(user: User) -> Token:
    claims = {"sub": str(user.id), "role": user.role}
    if user.tenant_id is not None:
        claims["tenant_id"] = user.tenant_id
    access_token = create_access_token(data=claims)
    return Token(access_token=access_token, user=UserResponse.model_validate(user))


def _issue_verification(user: User) -> tuple[str, str]:
    """Create email-verify JWT + 6-digit OTP; store OTP and return (token, otp)."""
    token = create_access_token(
        data={"sub": str(user.id), "type": "email_verify"},
        expires_delta=timedelta(hours=24),
    )
    otp = generate_otp()
    store_otp(user.id, otp, purpose="email")
    return token, otp


def _record_login(user: User, request: Request, db: Session, success: bool, reason: str = None):
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    history = LoginHistory(
        user_id=user.id, ip_address=ip, user_agent=ua,
        device_name=request.headers.get("x-device-name"),
        success=success, failure_reason=reason,
    )
    db.add(history)
    db.commit()


@router.post("/login")
@rate_limit(max_attempts=5, window_seconds=60)
def login(request: LoginRequest, request_obj: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.password):
        _record_login(user or User(email=request.email), request_obj, db, False, "Invalid credentials")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not user.is_active:
        _record_login(user, request_obj, db, False, "Account disabled")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled")

    if user.is_2fa_enabled and user.totp_secret:
        _record_login(user, request_obj, db, True, "2FA pending")
        temp = create_access_token(
            data={"sub": str(user.id), "type": "2fa_pending"},
            expires_delta=timedelta(minutes=5),
        )
        return {
            "requires_2fa": True,
            "temp_token": temp,
            "message": "Enter the 6-digit code from your authenticator app",
        }

    _record_login(user, request_obj, db, True)
    token = _token_for_user(user)
    jti = str(uuid.uuid4())
    session = UserSession(
        user_id=user.id, token_jti=jti,
        device_name=request_obj.headers.get("x-device-name"),
        device_type=request_obj.headers.get("x-device-type"),
        ip_address=request_obj.client.host if request_obj.client else None,
        user_agent=request_obj.headers.get("user-agent"),
        expired_at=datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    db.add(session)
    db.commit()
    token.access_token = create_access_token(data={"sub": str(user.id), "role": user.role, "jti": jti})
    if user.tenant_id is not None:
        token.access_token = create_access_token(
            data={"sub": str(user.id), "role": user.role, "jti": jti, "tenant_id": user.tenant_id}
        )
    return token


@router.post("/2fa/verify-login", response_model=Token)
@rate_limit(max_attempts=5, window_seconds=60)
def verify_2fa_login(request: TwoFALoginRequest, request_obj: Request, db: Session = Depends(get_db)):
    try:
        payload = decode_token(request.temp_token)
        if payload.get("type") != "2fa_pending":
            raise HTTPException(status_code=400, detail="Invalid 2FA challenge token")
        user_id = int(payload["sub"])
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or expired 2FA challenge token")

    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not user or not user.is_2fa_enabled or not user.totp_secret:
        raise HTTPException(status_code=400, detail="2FA not enabled for this account")
    if not verify_totp(user.totp_secret, request.code):
        raise HTTPException(status_code=401, detail="Invalid 2FA code")
    return _token_for_user(user)


@router.post("/register", response_model=Token)
@rate_limit(max_attempts=3, window_seconds=60)
def register(request: RegisterRequest, request_obj: Request, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == request.email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    user = User(
        name=request.name,
        email=request.email,
        password=get_password_hash(request.password),
        phone=request.phone,
        role="user",
        is_verified=False,
        api_key=create_access_token({"sub": request.email, "type": "api"}),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token, otp = _issue_verification(user)
    send_verification_email(user.email, token, otp=otp)
    send_welcome_email(user.email, user.name)
    publish_typed(EventType.USER_REGISTERED, {"user_id": user.id, "email": user.email}, user_id=user.id)

    return _token_for_user(user)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)


@router.put("/me", response_model=UserResponse)
def update_me(data: UserUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(current_user, key, value)
    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)


@router.post("/form-login", response_model=Token)
@rate_limit(max_attempts=5, window_seconds=60)
def form_login(form: OAuth2PasswordRequestForm = Depends(), request_obj: Request = None, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if user.is_2fa_enabled and user.totp_secret:
        # OAuth2 form flow cannot complete 2FA; use JSON login for 2FA users
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="2FA enabled — use POST /api/auth/login then /api/auth/2fa/verify-login",
        )
    return _token_for_user(user)


@router.post("/forgot-password")
@rate_limit(max_attempts=3, window_seconds=120)
def forgot_password(request: ForgotPasswordRequest, request_obj: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        return {"message": "If that email exists, a reset link has been sent"}
    token = create_access_token(
        data={"sub": str(user.id), "type": "password_reset"},
        expires_delta=timedelta(hours=1),
    )
    send_password_reset_email(user.email, token)
    return {"message": "If that email exists, a reset link has been sent"}


@router.post("/reset-password")
def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    try:
        payload = decode_token(request.token)
        if payload.get("type") != "password_reset":
            raise HTTPException(status_code=400, detail="Invalid token")
        user_id = int(payload.get("sub"))
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.password = get_password_hash(request.password)
    db.commit()
    return {"message": "Password reset successfully"}


@router.post("/verify-email")
def verify_email(request: VerifyEmailRequest, db: Session = Depends(get_db)):
    try:
        payload = decode_token(request.token)
        if payload.get("type") != "email_verify":
            raise HTTPException(status_code=400, detail="Invalid token")
        user_id = int(payload.get("sub"))
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_verified = True
    db.commit()
    publish_typed(EventType.USER_VERIFIED, {"user_id": user.id}, user_id=user.id, tenant_id=user.tenant_id)
    return {"message": "Email verified successfully"}


@router.post("/verify-otp")
@rate_limit(max_attempts=5, window_seconds=60)
def verify_email_otp(request: VerifyOtpRequest, request_obj: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid email or OTP")
    if user.is_verified:
        return {"message": "Email already verified"}
    if not verify_otp(user.id, request.otp, purpose="email"):
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    user.is_verified = True
    db.commit()
    publish_typed(EventType.USER_VERIFIED, {"user_id": user.id, "method": "otp"}, user_id=user.id)
    return {"message": "Email verified successfully"}


@router.post("/send-verification")
@rate_limit(max_attempts=3, window_seconds=120)
def send_verification(request_obj: Request, current_user: User = Depends(get_current_user)):
    if current_user.is_verified:
        return {"message": "Email already verified"}
    token, otp = _issue_verification(current_user)
    send_verification_email(current_user.email, token, otp=otp)
    return {"message": "Verification email sent", "otp_hint": "Check your inbox for a 6-digit code"}


# ── 2FA (TOTP) ──────────────────────────────────────────────────────────────

@router.post("/2fa/setup")
def setup_2fa(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Generate a new TOTP secret and QR code. Does not enable 2FA until /2fa/enable."""
    if current_user.is_2fa_enabled:
        raise HTTPException(status_code=400, detail="2FA is already enabled. Disable it first to reconfigure.")
    secret = generate_totp_secret()
    current_user.totp_secret = secret
    # keep is_2fa_enabled=False until confirmed
    db.commit()
    uri = provisioning_uri(secret, current_user.email)
    return {
        "secret": secret,
        "provisioning_uri": uri,
        "qr_code": qr_code_data_url(uri),
        "message": "Scan the QR code with your authenticator app, then call /2fa/enable with a code",
    }


@router.post("/2fa/enable")
def enable_2fa(request: TwoFACodeRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.totp_secret:
        raise HTTPException(status_code=400, detail="Call /2fa/setup first")
    if current_user.is_2fa_enabled:
        return {"message": "2FA already enabled"}
    if not verify_totp(current_user.totp_secret, request.code):
        raise HTTPException(status_code=400, detail="Invalid 2FA code — check your authenticator app")
    current_user.is_2fa_enabled = True
    db.commit()
    return {"message": "2FA enabled successfully", "is_2fa_enabled": True}


@router.post("/2fa/disable")
def disable_2fa(request: TwoFACodeRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user.is_2fa_enabled:
        return {"message": "2FA is not enabled"}
    if not current_user.totp_secret or not verify_totp(current_user.totp_secret, request.code):
        raise HTTPException(status_code=400, detail="Invalid 2FA code")
    current_user.is_2fa_enabled = False
    current_user.totp_secret = None
    db.commit()
    return {"message": "2FA disabled", "is_2fa_enabled": False}


@router.get("/2fa/status")
def twofa_status(current_user: User = Depends(get_current_user)):
    return {
        "is_2fa_enabled": bool(current_user.is_2fa_enabled),
        "has_secret": bool(current_user.totp_secret),
    }


# ── Invites ─────────────────────────────────────────────────────────────────

@router.post("/invite")
def create_invite(
    request: InviteCreateRequest,
    current_user: User = Depends(require_role("admin", "user")),
    db: Session = Depends(get_db),
):
    """Create a pending invited user and email an accept link."""
    if request.role not in ("user", "agent", "admin"):
        raise HTTPException(status_code=400, detail="Invalid role")
    if request.role == "admin" and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Only admins can invite admins")

    existing = db.query(User).filter(User.email == request.email).first()
    if existing and existing.invite_accepted_at is None and existing.invite_token:
        # refresh invite
        token = secrets.token_urlsafe(32)
        existing.invite_token = token
        existing.name = request.name or existing.name
        existing.role = request.role
        db.commit()
        send_invite_email(existing.email, token, current_user.name, request.role)
        return {"message": "Invite re-sent", "email": existing.email}
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    token = secrets.token_urlsafe(32)
    tenant_id = request.tenant_id if request.tenant_id is not None else current_user.tenant_id
    user = User(
        name=request.name,
        email=request.email,
        password=get_password_hash(secrets.token_urlsafe(16)),  # placeholder until accept
        phone=request.phone,
        role=request.role,
        is_active=False,
        is_verified=False,
        invite_token=token,
        tenant_id=tenant_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    send_invite_email(user.email, token, current_user.name, request.role)
    publish_typed(
        EventType.USER_INVITED,
        {"user_id": user.id, "email": user.email, "invited_by": current_user.id},
        user_id=current_user.id,
        tenant_id=tenant_id,
    )
    return {"message": "Invite sent", "email": user.email, "user_id": user.id}


@router.get("/invite/{token}")
def get_invite(token: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.invite_token == token).first()
    if not user:
        raise HTTPException(status_code=404, detail="Invite not found or already used")
    return {
        "email": user.email,
        "name": user.name,
        "role": user.role,
        "tenant_id": user.tenant_id,
    }


@router.post("/accept-invite", response_model=Token)
@rate_limit(max_attempts=5, window_seconds=60)
def accept_invite(request: AcceptInviteRequest, request_obj: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.invite_token == request.token).first()
    if not user:
        raise HTTPException(status_code=404, detail="Invite not found or already used")
    user.password = get_password_hash(request.password)
    if request.name:
        user.name = request.name
    user.is_active = True
    user.is_verified = True
    user.invite_token = None
    user.invite_accepted_at = datetime.now(timezone.utc)
    user.api_key = create_access_token({"sub": user.email, "type": "api"})
    db.commit()
    db.refresh(user)
    return _token_for_user(user)


@router.post("/logout")
def logout(request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from jose import jwt, JWTError
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        try:
            payload = jwt.decode(auth[7:], settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            jti = payload.get("jti")
            if jti:
                session = db.query(UserSession).filter(UserSession.token_jti == jti).first()
                if session:
                    session.is_active = False
                    db.commit()
        except (JWTError, Exception):
            pass
    return {"message": "Logged out successfully"}


@router.get("/sessions", response_model=list[UserSessionResponse])
def list_sessions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = db.query(UserSession).filter(
        UserSession.user_id == current_user.id
    ).order_by(UserSession.last_activity_at.desc()).all()
    return [UserSessionResponse.model_validate(s) for s in sessions]


@router.delete("/sessions/{session_id}")
def revoke_session(session_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    session = db.query(UserSession).filter(
        UserSession.id == session_id, UserSession.user_id == current_user.id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    session.is_active = False
    db.commit()
    return {"message": "Session revoked"}


@router.get("/login-history", response_model=list[LoginHistoryResponse])
def login_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    page: int = 1,
    limit: int = 20,
):
    query = db.query(LoginHistory).filter(LoginHistory.user_id == current_user.id)
    total = query.count()
    items = query.order_by(LoginHistory.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {"items": [LoginHistoryResponse.model_validate(h) for h in items], "total": total, "page": page, "limit": limit}
