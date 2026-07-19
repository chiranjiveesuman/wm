from app.core.security import get_password_hash, create_access_token
from app.models.user import User
from app.models.plan import Plan
from app.models.order import Order


def test_list_orders_as_admin(client, db_session):
    admin = User(name="Admin", email="admin@example.com",
                 password=get_password_hash("secret123"), role="admin", is_active=True)
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    plan = Plan(name="Starter", price=29, duration_days=30)
    db_session.add(plan)
    db_session.commit()
    db_session.refresh(plan)

    payer = User(name="Payer", email="payer@example.com",
                 password=get_password_hash("secret123"), role="user", is_active=True)
    db_session.add(payer)
    db_session.commit()
    db_session.refresh(payer)

    order = Order(user_id=payer.id, plan_id=plan.id, amount=29.0, currency="USD", status="completed")
    db_session.add(order)
    db_session.commit()

    token = create_access_token(data={"sub": str(admin.id), "role": admin.role})
    resp = client.get("/api/admin/orders", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["amount"] == 29.0
    assert body["items"][0]["user_email"] == "payer@example.com"


def test_list_orders_denies_non_admin(client, db_session):
    user = User(name="User", email="plainuser@example.com",
                password=get_password_hash("secret123"), role="user", is_active=True)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    token = create_access_token(data={"sub": str(user.id), "role": user.role})
    resp = client.get("/api/admin/orders", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 403


def test_list_orders_empty_state(client, db_session):
    admin = User(name="Admin2", email="admin2@example.com",
                 password=get_password_hash("secret123"), role="admin", is_active=True)
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    token = create_access_token(data={"sub": str(admin.id), "role": admin.role})
    resp = client.get("/api/admin/orders", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 0
    assert body["items"] == []
