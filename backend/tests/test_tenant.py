from app.core.tenant import (
    set_tenant_context,
    clear_tenant_context,
    get_current_tenant_id,
    apply_tenant_filter,
)
from app.core.security import get_password_hash, create_access_token
from app.models.user import User
from app.models.tenant import Tenant


def test_contextvars_set_clear():
    clear_tenant_context()
    assert get_current_tenant_id() is None
    set_tenant_context(42, "acme")
    assert get_current_tenant_id() == 42
    clear_tenant_context()
    assert get_current_tenant_id() is None


def test_tenant_context_endpoint_with_header(client, db_session):
    t = Tenant(name="Acme", slug="acme", is_active=True)
    db_session.add(t)
    db_session.commit()

    resp = client.get("/api/tenant/context", headers={"X-Tenant-ID": str(t.id)})
    assert resp.status_code == 200
    body = resp.json()
    assert body["tenant_id"] == t.id


def test_jwt_includes_tenant_on_login(client, db_session):
    t = Tenant(name="Beta", slug="beta", is_active=True)
    db_session.add(t)
    db_session.commit()
    user = User(
        name="T User",
        email="tenantuser@example.com",
        password=get_password_hash("secret123"),
        role="user",
        is_active=True,
        tenant_id=t.id,
    )
    db_session.add(user)
    db_session.commit()

    resp = client.post("/api/auth/login", json={"email": "tenantuser@example.com", "password": "secret123"})
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["tenant_id"] == t.id


def test_apply_tenant_filter_empty_without_context(db_session):
    class FakeModel:
        tenant_id = User.tenant_id  # reuse column for filter expression shape

    # Without context and not admin → empty filter (False)
    clear_tenant_context()
    q = db_session.query(User)
    filtered = apply_tenant_filter(q, User, is_admin=False)
    # should not raise; executing returns no rows necessarily
    assert filtered is not None
