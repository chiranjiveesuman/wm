import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from starlette.testclient import TestClient

from app.main import app
from app.core.database import Base, get_db
from app.core import rate_limiter

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def _reset_rate_limiter():
    rate_limiter._attempts.clear()
    yield
    rate_limiter._attempts.clear()


@pytest.fixture()
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    # Tenant middleware uses SessionLocal for header resolution — point it at the test DB
    import app.main as main_mod
    import app.core.database as db_mod
    original_session = main_mod.SessionLocal
    main_mod.SessionLocal = TestingSessionLocal
    db_mod.SessionLocal = TestingSessionLocal
    try:
        yield TestClient(app)
    finally:
        main_mod.SessionLocal = original_session
        db_mod.SessionLocal = original_session
        app.dependency_overrides.clear()

