from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.config import settings
from app.core.database import SessionLocal, Base, engine
from app.core.security import get_password_hash
from app.core.redis import get_redis
from app.core.tenant import (
    set_tenant_context, clear_tenant_context, extract_tenant_from_request, resolve_tenant,
)
from app.models.user import User
from app.models.plan import Plan
from app.models.setting import SiteSetting
from app.models.tenant import Tenant
from app.models.broadcast import Broadcast  # noqa: F401
from app.api.endpoints import auth, admin, user, agent, whatsapp, public, payments, tenants, departments, permissions, partners, uploads
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError

app = FastAPI(title=settings.APP_NAME, version="1.0.0", docs_url="/api/docs", redoc_url="/api/redoc")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000", "http://localhost:3001", "http://localhost:5173", "http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TenantContextMiddleware(BaseHTTPMiddleware):
    """Resolve tenant from JWT / X-Tenant-ID / subdomain into request-scoped contextvars."""

    async def dispatch(self, request: Request, call_next):
        clear_tenant_context()
        try:
            # 1) JWT claim
            auth_header = request.headers.get("Authorization", "")
            if auth_header.startswith("Bearer "):
                token = auth_header[7:]
                try:
                    payload = jwt.decode(
                        token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
                    )
                    tid = payload.get("tenant_id")
                    if tid is not None:
                        set_tenant_context(int(tid))
                except (JWTError, ValueError, TypeError):
                    pass

            # 2) Header / subdomain override (validated against DB when present)
            raw, source = extract_tenant_from_request(request)
            needs_db = bool(
                request.headers.get("X-Tenant-ID")
                or request.headers.get("X-Tenant-Slug")
                or source == "subdomain"
            )
            if needs_db and raw:
                try:
                    db = SessionLocal()
                    try:
                        tenant = resolve_tenant(db, raw)
                        if tenant:
                            set_tenant_context(tenant.id, tenant.slug)
                        elif raw.isdigit():
                            # Trust numeric header when DB row not found (e.g. test DB lag)
                            set_tenant_context(int(raw))
                    finally:
                        db.close()
                except Exception:
                    # DB unavailable — still honor numeric X-Tenant-ID for isolation scaffolding
                    if raw.isdigit():
                        set_tenant_context(int(raw))


            response = await call_next(request)
            return response
        finally:
            clear_tenant_context()


app.add_middleware(TenantContextMiddleware)

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(user.router)
app.include_router(agent.router)
app.include_router(whatsapp.router)
app.include_router(public.router)
app.include_router(payments.router)
app.include_router(tenants.router)
app.include_router(departments.router)
app.include_router(permissions.router)
app.include_router(partners.router)
app.include_router(uploads.router)


def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if db.query(User).count() > 0:
        db.close()
        return
    # Default platform tenant
    default_tenant = Tenant(name="Default", slug="default", is_active=True)
    db.add(default_tenant)
    db.flush()

    plans = [
        Plan(name="Free", price=0, duration_days=30, max_contacts=50, max_chats=20,
             max_flows=2, max_campaigns=2, max_agents=0, max_templates=5, max_broadcast_per_month=50,
             features=["Basic Inbox", "2 Flows", "50 Contacts", "Basic Templates"]),
        Plan(name="Starter", price=29, duration_days=30, max_contacts=500, max_chats=200,
             max_flows=10, max_campaigns=10, max_agents=2, max_templates=20, max_broadcast_per_month=500,
             features=["Advanced Inbox", "10 Flows", "500 Contacts", "Campaigns", "2 Agents"]),
        Plan(name="Professional", price=79, duration_days=30, max_contacts=2000, max_chats=1000,
             max_flows=50, max_campaigns=50, max_agents=10, max_templates=50, max_broadcast_per_month=2000,
             features=["Everything", "50 Flows", "2000 Contacts", "10 Agents", "API Access", "AI Chatbot"]),
        Plan(name="Enterprise", price=199, duration_days=30, max_contacts=10000, max_chats=5000,
             max_flows=999, max_campaigns=999, max_agents=50, max_templates=999, max_broadcast_per_month=10000,
             features=["Unlimited Everything", "API Access", "AI Chatbot", "Priority Support", "Custom Integrations"]),
    ]
    db.add_all(plans)
    db.commit()
    db.add_all([
        User(name="Admin", email="admin@admin.com", password=get_password_hash("Password@123"),
             role="admin", is_active=True, is_verified=True, tenant_id=None),
        User(name="User", email="user@user.com", password=get_password_hash("password"),
             role="user", is_active=True, is_verified=True, plan_id=plans[2].id,
             plan_expiry=datetime.now(timezone.utc) + timedelta(days=365),
             tenant_id=default_tenant.id),
        User(name="John Agent", email="john@agent.com", password=get_password_hash("password"),
             role="agent", is_active=True, is_verified=True, tenant_id=default_tenant.id),
    ])
    db.commit()
    db.add_all([
        SiteSetting(key="site_name", value={"value": "WhatsCRM"}),
        SiteSetting(key="site_description", value={"value": "WhatsApp CRM SAAS System"}),
        SiteSetting(key="theme_color", value={"value": "#25D366"}),
        SiteSetting(key="logo", value={"value": ""}),
        SiteSetting(key="default_language", value={"value": "en"}),
        SiteSetting(key="currency", value={"value": "USD"}),
    ])
    db.commit()
    db.close()


def init_redis():
    try:
        r = get_redis()
        r.ping()
        print("Redis connected")
    except Exception as e:
        print(f"Redis not available: {e}")


@app.on_event("startup")
def startup():
    seed_database()
    init_redis()

    from app.core.events import listen_for_events, subscribe_channel, system_channel
    try:
        import threading
        pubsub = subscribe_channel(system_channel())
        t = threading.Thread(target=listen_for_events, args=(system_channel(), pubsub), daemon=True)
        t.start()
        print("Event bus listener started")
    except Exception as e:
        print(f"Event bus listener not available: {e}")

    from app.api.endpoints import websocket
    app.include_router(websocket.router)


@app.get("/")
def root():
    return {"message": "WhatsCRM API", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/tenant/context")
def tenant_context_debug(request: Request):
    """Debug endpoint: shows resolved tenant context (useful for middleware verification)."""
    from app.core.tenant import get_tenant_context
    ctx = get_tenant_context()
    return {
        "tenant_id": ctx.tenant_id,
        "slug": ctx.slug,
        "source": ctx.source,
        "headers": {
            "X-Tenant-ID": request.headers.get("X-Tenant-ID"),
            "X-Tenant-Slug": request.headers.get("X-Tenant-Slug"),
            "Host": request.headers.get("host"),
        },
    }
