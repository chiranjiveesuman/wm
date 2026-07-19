from app.core.security import get_password_hash
from app.models.user import User


def test_login_success(client, db_session):
    user = User(name="Test User", email="test@example.com",
                password=get_password_hash("secret123"), role="user", is_active=True)
    db_session.add(user)
    db_session.commit()

    resp = client.post("/api/auth/login", json={"email": "test@example.com", "password": "secret123"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == "test@example.com"


def test_login_wrong_password(client, db_session):
    user = User(name="Test User", email="test2@example.com",
                password=get_password_hash("secret123"), role="user", is_active=True)
    db_session.add(user)
    db_session.commit()

    resp = client.post("/api/auth/login", json={"email": "test2@example.com", "password": "wrong"})
    assert resp.status_code == 401


def test_login_disabled_account(client, db_session):
    user = User(name="Disabled User", email="disabled@example.com",
                password=get_password_hash("secret123"), role="user", is_active=False)
    db_session.add(user)
    db_session.commit()

    resp = client.post("/api/auth/login", json={"email": "disabled@example.com", "password": "secret123"})
    assert resp.status_code == 403


def test_register_new_user(client, db_session):
    resp = client.post("/api/auth/register", json={
        "name": "New User", "email": "new@example.com", "password": "secret123"
    })
    assert resp.status_code == 200
    body = resp.json()
    assert body["user"]["email"] == "new@example.com"
    assert body["user"]["role"] == "user"


def test_register_duplicate_email(client, db_session):
    user = User(name="Existing", email="dup@example.com",
                password=get_password_hash("secret123"), role="user", is_active=True)
    db_session.add(user)
    db_session.commit()

    resp = client.post("/api/auth/register", json={
        "name": "Another", "email": "dup@example.com", "password": "secret123"
    })
    assert resp.status_code == 400
