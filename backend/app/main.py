from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import SessionLocal, Base, engine
from app.core.security import get_password_hash
from app.models.user import User
from app.models.plan import Plan
from app.models.setting import SiteSetting
from app.api.endpoints import auth, admin, user, agent, whatsapp, public
from datetime import datetime, timedelta

app = FastAPI(title=settings.APP_NAME, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000", "http://localhost:3001", "http://localhost:5173", "http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(user.router)
app.include_router(agent.router)
app.include_router(whatsapp.router)
app.include_router(public.router)

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if db.query(User).count() > 0:
        db.close()
        return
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
             role="admin", is_active=True, is_verified=True, api_key="admin-api-key-whatscrm"),
        User(name="User", email="user@user.com", password=get_password_hash("password"),
             role="user", is_active=True, is_verified=True, plan_id=plans[2].id,
             plan_expiry=datetime.utcnow() + timedelta(days=365), api_key="user-api-key-whatscrm"),
        User(name="John Agent", email="john@agent.com", password=get_password_hash("password"),
             role="agent", is_active=True, is_verified=True, api_key="agent-api-key-whatscrm"),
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

@app.on_event("startup")
def startup():
    seed_database()

@app.get("/")
def root():
    return {"message": "WhatsCRM API", "version": "1.0.0"}

@app.get("/health")
def health():
    return {"status": "ok"}
