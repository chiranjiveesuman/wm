"""Seed database with initial data"""
from app.core.database import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models.user import User
from app.models.plan import Plan
from app.models.setting import SiteSetting
from app.models.tenant import Tenant
from app.models.permission import Permission, PermissionGroup, RolePermission
from app.models.department import Department
from datetime import datetime, timedelta, timezone


def seed_permissions(db):
    if db.query(Permission).count() > 0:
        return

    groups = {
        "users": PermissionGroup(name="Users", description="User management", sort_order=1),
        "contacts": PermissionGroup(name="Contacts", description="Contact management", sort_order=2),
        "chats": PermissionGroup(name="Chats", description="Chat & messaging", sort_order=3),
        "flows": PermissionGroup(name="Flows", description="Flow builder", sort_order=4),
        "templates": PermissionGroup(name="Templates", description="Message templates", sort_order=5),
        "campaigns": PermissionGroup(name="Campaigns", description="Campaign management", sort_order=6),
        "broadcasts": PermissionGroup(name="Broadcasts", description="Broadcast management", sort_order=7),
        "reports": PermissionGroup(name="Reports", description="Reports & analytics", sort_order=8),
        "settings": PermissionGroup(name="Settings", description="System settings", sort_order=9),
        "billing": PermissionGroup(name="Billing", description="Billing & plans", sort_order=10),
    }
    db.add_all(groups.values())
    db.flush()

    perms = [
        # Users
        Permission(codename="users.view", name="View users", group_id=groups["users"].id),
        Permission(codename="users.create", name="Create users", group_id=groups["users"].id),
        Permission(codename="users.edit", name="Edit users", group_id=groups["users"].id),
        Permission(codename="users.delete", name="Delete users", group_id=groups["users"].id),
        Permission(codename="users.invite", name="Invite users", group_id=groups["users"].id),
        # Contacts
        Permission(codename="contacts.view", name="View contacts", group_id=groups["contacts"].id),
        Permission(codename="contacts.create", name="Create contacts", group_id=groups["contacts"].id),
        Permission(codename="contacts.edit", name="Edit contacts", group_id=groups["contacts"].id),
        Permission(codename="contacts.delete", name="Delete contacts", group_id=groups["contacts"].id),
        Permission(codename="contacts.import", name="Import contacts", group_id=groups["contacts"].id),
        Permission(codename="contacts.export", name="Export contacts", group_id=groups["contacts"].id),
        # Chats
        Permission(codename="chats.view", name="View chats", group_id=groups["chats"].id),
        Permission(codename="chats.send", name="Send messages", group_id=groups["chats"].id),
        Permission(codename="chats.assign", name="Assign chats", group_id=groups["chats"].id),
        Permission(codename="chats.transfer", name="Transfer chats", group_id=groups["chats"].id),
        Permission(codename="chats.resolve", name="Resolve chats", group_id=groups["chats"].id),
        # Flows
        Permission(codename="flows.view", name="View flows", group_id=groups["flows"].id),
        Permission(codename="flows.create", name="Create flows", group_id=groups["flows"].id),
        Permission(codename="flows.edit", name="Edit flows", group_id=groups["flows"].id),
        Permission(codename="flows.delete", name="Delete flows", group_id=groups["flows"].id),
        Permission(codename="flows.publish", name="Publish flows", group_id=groups["flows"].id),
        # Templates
        Permission(codename="templates.view", name="View templates", group_id=groups["templates"].id),
        Permission(codename="templates.create", name="Create templates", group_id=groups["templates"].id),
        Permission(codename="templates.edit", name="Edit templates", group_id=groups["templates"].id),
        Permission(codename="templates.delete", name="Delete templates", group_id=groups["templates"].id),
        # Campaigns
        Permission(codename="campaigns.view", name="View campaigns", group_id=groups["campaigns"].id),
        Permission(codename="campaigns.create", name="Create campaigns", group_id=groups["campaigns"].id),
        Permission(codename="campaigns.edit", name="Edit campaigns", group_id=groups["campaigns"].id),
        Permission(codename="campaigns.send", name="Send campaigns", group_id=groups["campaigns"].id),
        # Broadcasts
        Permission(codename="broadcasts.view", name="View broadcasts", group_id=groups["broadcasts"].id),
        Permission(codename="broadcasts.create", name="Create broadcasts", group_id=groups["broadcasts"].id),
        Permission(codename="broadcasts.send", name="Send broadcasts", group_id=groups["broadcasts"].id),
        # Reports
        Permission(codename="reports.view", name="View reports", group_id=groups["reports"].id),
        Permission(codename="reports.export", name="Export reports", group_id=groups["reports"].id),
        # Settings
        Permission(codename="settings.view", name="View settings", group_id=groups["settings"].id),
        Permission(codename="settings.edit", name="Edit settings", group_id=groups["settings"].id),
        # Billing
        Permission(codename="billing.view", name="View billing", group_id=groups["billing"].id),
        Permission(codename="billing.manage", name="Manage billing", group_id=groups["billing"].id),
    ]
    db.add_all(perms)
    db.flush()

    mappings = [
        RolePermission(role="admin", permission_codename=p.codename)
        for p in perms
    ]
    user_perms = [
        "contacts.view", "contacts.create", "contacts.edit", "contacts.delete",
        "chats.view", "chats.send",
        "flows.view", "flows.create", "flows.edit",
        "templates.view", "templates.create", "templates.edit",
        "campaigns.view", "campaigns.create",
        "broadcasts.view", "broadcasts.create",
        "reports.view",
    ]
    mappings.extend(
        RolePermission(role="user", permission_codename=c)
        for c in user_perms
    )
    agent_perms = [
        "contacts.view", "chats.view", "chats.send", "chats.assign",
        "chats.resolve", "chats.transfer",
    ]
    mappings.extend(
        RolePermission(role="agent", permission_codename=c)
        for c in agent_perms
    )
    db.add_all(mappings)
    db.commit()


def seed_departments(db):
    if db.query(Department).count() > 0:
        return
    depts = [
        Department(name="General", description="General inquiries"),
        Department(name="Sales", description="Sales team"),
        Department(name="Support", description="Customer support"),
        Department(name="Billing", description="Billing & payments"),
    ]
    db.add_all(depts)
    db.commit()


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if db.query(User).count() > 0:
        print("Database already seeded")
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

    default_tenant = Tenant(name="Default", slug="default", is_active=True)
    db.add(default_tenant)
    db.flush()

    admin = User(
        name="Admin", email="admin@admin.com",
        password=get_password_hash("Password@123"),
        role="admin", is_active=True, is_verified=True,
    )
    user = User(
        name="User", email="user@user.com",
        password=get_password_hash("password"),
        role="user", is_active=True, is_verified=True, plan_id=plans[2].id,
        plan_expiry=datetime.now(timezone.utc) + timedelta(days=365),
        tenant_id=default_tenant.id,
    )
    agent = User(
        name="John Agent", email="john@agent.com",
        password=get_password_hash("password"),
        role="agent", is_active=True, is_verified=True,
        tenant_id=default_tenant.id,
    )
    db.add_all([admin, user, agent])
    db.commit()

    settings = [
        SiteSetting(key="site_name", value={"value": "WhatsCRM"}),
        SiteSetting(key="site_description", value={"value": "WhatsApp CRM SAAS System"}),
        SiteSetting(key="theme_color", value={"value": "#25D366"}),
        SiteSetting(key="logo", value={"value": ""}),
        SiteSetting(key="default_language", value={"value": "en"}),
        SiteSetting(key="currency", value={"value": "USD"}),
    ]
    db.add_all(settings)
    db.commit()

    seed_permissions(db)
    seed_departments(db)

    db.close()
    print("Database seeded successfully!")


if __name__ == "__main__":
    seed()
