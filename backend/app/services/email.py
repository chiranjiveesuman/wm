from app.core.config import settings


def _enqueue(to: str, subject: str, html: str) -> None:
    """Enqueue email via Celery; swallow broker errors so auth flows stay usable offline."""
    try:
        from app.workers.email_tasks import send_email as send_email_task
        send_email_task.delay(to, subject, html)
    except Exception as exc:
        print(f"[email] enqueue failed for {to}: {exc}")


def send_verification_email(to: str, token: str, otp: str | None = None):
    link = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    otp_block = ""
    if otp:
        otp_block = f"""
        <p>Or enter this verification code:</p>
        <p style="font-size:28px;font-weight:bold;letter-spacing:6px;">{otp}</p>
        <p style="color:#666;font-size:12px;">Code expires in 10 minutes.</p>
        """
    html = f"""
    <h2>Verify your email</h2>
    <p>Click the link below to verify your email address:</p>
    <a href="{link}">{link}</a>
    {otp_block}
    """
    _enqueue(to, "Verify your email", html)


def send_password_reset_email(to: str, token: str):
    link = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    html = f"""
    <h2>Reset your password</h2>
    <p>Click the link below to reset your password:</p>
    <a href="{link}">{link}</a>
    <p>This link expires in 1 hour.</p>
    """
    _enqueue(to, "Password Reset Request", html)


def send_welcome_email(to: str, name: str):
    html = f"""
    <h2>Welcome to {settings.APP_NAME}!</h2>
    <p>Hi {name},</p>
    <p>Your account has been created successfully. Start managing your conversations today.</p>
    """
    _enqueue(to, f"Welcome to {settings.APP_NAME}", html)


def send_invite_email(to: str, token: str, inviter_name: str, role: str = "user"):
    link = f"{settings.FRONTEND_URL}/accept-invite?token={token}"
    html = f"""
    <h2>You're invited to {settings.APP_NAME}</h2>
    <p>{inviter_name} invited you to join as <strong>{role}</strong>.</p>
    <p>Accept your invitation:</p>
    <a href="{link}">{link}</a>
    <p>This link expires in 7 days.</p>
    """
    _enqueue(to, f"Invitation to {settings.APP_NAME}", html)
