def test_health_endpoint_does_not_need_db(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_db_session_fixture_is_isolated(db_session):
    from app.models.user import User
    assert db_session.query(User).count() == 0
