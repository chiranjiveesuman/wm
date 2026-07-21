import pyotp
from app.core.security import get_password_hash, create_access_token
from app.core.otp import store_otp, generate_otp
from app.core.totp import generate_totp_secret
from app.models.user import User
from datetime import timedelta


def _auth_header(client, db_session, email="u2fa@example.com", password="secret123", **extra):
    user = User(
        name="2FA User",
        email=email,
        password=get_password_hash(password),
        role="user",
        is_active=True,
        is_verified=False,
        **extra,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    resp = client.post("/api/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200
    body = resp.json()
    if body.get("requires_2fa"):
        return user, body
    return user, {"Authorization": f"Bearer {body['access_token']}"}


def test_register_marks_unverified(client, db_session):
    resp = client.post("/api/auth/register", json={
        "name": "New", "email": "newverify@example.com", "password": "secret123"
    })
    assert resp.status_code == 200
    assert resp.json()["user"]["is_verified"] is False


def test_verify_email_token(client, db_session):
    user = User(
        name="V", email="vtoken@example.com",
        password=get_password_hash("secret123"), role="user", is_active=True, is_verified=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    token = create_access_token(
        {"sub": str(user.id), "type": "email_verify"},
        expires_delta=timedelta(hours=1),
    )
    resp = client.post("/api/auth/verify-email", json={"token": token})
    assert resp.status_code == 200
    db_session.refresh(user)
    assert user.is_verified is True


def test_verify_otp(client, db_session):
    user = User(
        name="O", email="votp@example.com",
        password=get_password_hash("secret123"), role="user", is_active=True, is_verified=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    code = generate_otp()
    store_otp(user.id, code, purpose="email")
    resp = client.post("/api/auth/verify-otp", json={"email": "votp@example.com", "otp": code})
    assert resp.status_code == 200
    db_session.refresh(user)
    assert user.is_verified is True


def test_verify_otp_wrong(client, db_session):
    user = User(
        name="O2", email="votp2@example.com",
        password=get_password_hash("secret123"), role="user", is_active=True, is_verified=False,
    )
    db_session.add(user)
    db_session.commit()
    store_otp(user.id, "123456", purpose="email")
    resp = client.post("/api/auth/verify-otp", json={"email": "votp2@example.com", "otp": "000000"})
    assert resp.status_code == 400


def test_2fa_setup_enable_login_challenge(client, db_session):
    user = User(
        name="TFA", email="tfa@example.com",
        password=get_password_hash("secret123"), role="user", is_active=True, is_verified=True,
    )
    db_session.add(user)
    db_session.commit()
    login = client.post("/api/auth/login", json={"email": "tfa@example.com", "password": "secret123"})
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    setup = client.post("/api/auth/2fa/setup", headers=headers)
    assert setup.status_code == 200
    secret = setup.json()["secret"]
    assert setup.json()["qr_code"].startswith("data:image/png;base64,")

    code = pyotp.TOTP(secret).now()
    en = client.post("/api/auth/2fa/enable", headers=headers, json={"code": code})
    assert en.status_code == 200
    assert en.json()["is_2fa_enabled"] is True

    # Login now requires 2FA
    login2 = client.post("/api/auth/login", json={"email": "tfa@example.com", "password": "secret123"})
    assert login2.status_code == 200
    body = login2.json()
    assert body.get("requires_2fa") is True
    temp = body["temp_token"]

    # temp token cannot access /me
    bad = client.get("/api/auth/me", headers={"Authorization": f"Bearer {temp}"})
    assert bad.status_code == 401

    code2 = pyotp.TOTP(secret).now()
    final = client.post("/api/auth/2fa/verify-login", json={"temp_token": temp, "code": code2})
    assert final.status_code == 200
    assert final.json()["access_token"]
    assert final.json()["user"]["email"] == "tfa@example.com"


def test_invite_and_accept(client, db_session):
    admin = User(
        name="Admin", email="invadmin@example.com",
        password=get_password_hash("secret123"), role="admin", is_active=True, is_verified=True,
    )
    db_session.add(admin)
    db_session.commit()
    login = client.post("/api/auth/login", json={"email": "invadmin@example.com", "password": "secret123"})
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    inv = client.post("/api/auth/invite", headers=headers, json={
        "email": "invited@example.com", "name": "Invited", "role": "agent"
    })
    assert inv.status_code == 200

    invited = db_session.query(User).filter(User.email == "invited@example.com").first()
    assert invited is not None
    assert invited.is_active is False
    token = invited.invite_token
    assert token

    info = client.get(f"/api/auth/invite/{token}")
    assert info.status_code == 200
    assert info.json()["email"] == "invited@example.com"

    acc = client.post("/api/auth/accept-invite", json={
        "token": token, "password": "newpass1", "name": "Invited User"
    })
    assert acc.status_code == 200
    assert acc.json()["user"]["is_active"] is True
    assert acc.json()["access_token"]

    # token consumed
    again = client.post("/api/auth/accept-invite", json={
        "token": token, "password": "newpass1"
    })
    assert again.status_code == 404
