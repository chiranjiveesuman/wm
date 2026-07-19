from app.core.security import get_password_hash, create_access_token
from app.models.user import User


def _make_user(db_session, role):
    user = User(name=f"{role.title()} User", email=f"{role}@example.com",
                password=get_password_hash("secret123"), role=role, is_active=True)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def _token_for(user):
    return create_access_token(data={"sub": str(user.id), "role": user.role})


def test_admin_route_allows_admin(client, db_session):
    admin = _make_user(db_session, "admin")
    resp = client.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {_token_for(admin)}"})
    assert resp.status_code == 200


def test_admin_route_denies_non_admin(client, db_session):
    user = _make_user(db_session, "user")
    resp = client.get("/api/admin/dashboard", headers={"Authorization": f"Bearer {_token_for(user)}"})
    assert resp.status_code == 403


def test_admin_route_denies_unauthenticated(client, db_session):
    resp = client.get("/api/admin/dashboard")
    assert resp.status_code == 401


def test_agent_route_allows_agent(client, db_session):
    agent = _make_user(db_session, "agent")
    resp = client.get("/api/agent/assigned-chats", headers={"Authorization": f"Bearer {_token_for(agent)}"})
    assert resp.status_code == 200


def test_agent_route_denies_non_agent(client, db_session):
    user = _make_user(db_session, "user")
    resp = client.get("/api/agent/assigned-chats", headers={"Authorization": f"Bearer {_token_for(user)}"})
    assert resp.status_code == 403
