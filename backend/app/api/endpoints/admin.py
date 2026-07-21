from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime, timedelta, timezone
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.user import User
from app.models.plan import Plan
from app.models.contact import Contact
from app.models.chat import Chat, Message
from app.models.flow import Flow
from app.models.template import Template, Campaign
from app.models.order import Order, Webhook
from app.models.setting import SiteSetting, LandingPageContent, ContactMessage
from app.models.broadcast import Broadcast
from app.schemas.schemas import (
    PlanCreate, PlanResponse, UserResponse, UserUpdate,
    DashboardStats, ContactResponse
)
from app.utils import generic_update

router = APIRouter(prefix="/api/admin", tags=["Admin"], dependencies=[Depends(require_role("admin"))])

@router.get("/dashboard")
def admin_dashboard(db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_plans = db.query(Plan).count()
    total_orders = db.query(Order).count()
    total_revenue = db.query(func.sum(Order.amount)).filter(Order.status == "completed").scalar() or 0
    total_chats = db.query(Chat).count()
    active_chats = db.query(Chat).filter(Chat.status == "active").count()
    total_contacts = db.query(Contact).count()
    total_flows = db.query(Flow).count()
    recent_users = db.query(User).order_by(User.created_at.desc()).limit(10).all()
    recent_orders = db.query(Order).order_by(Order.created_at.desc()).limit(10).all()
    return {
        "total_users": total_users,
        "total_plans": total_plans,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "total_chats": total_chats,
        "active_chats": active_chats,
        "total_contacts": total_contacts,
        "total_flows": total_flows,
        "recent_users": [UserResponse.model_validate(u).model_dump() for u in recent_users],
        "recent_orders": [
            {
                "id": o.id,
                "user_name": o.user.name if o.user else "N/A",
                "amount": o.amount,
                "status": o.status,
                "created_at": o.created_at
            } for o in recent_orders
        ]
    }

@router.get("/users")
def list_users(search: Optional[str] = None, page: int = 1, limit: int = 20, db: Session = Depends(get_db)):
    query = db.query(User)
    if search:
        query = query.filter(User.name.ilike(f"%{search}%") | User.email.ilike(f"%{search}%"))
    total = query.count()
    users = query.order_by(User.created_at.desc()).offset((page-1)*limit).limit(limit).all()
    return {"items": [UserResponse.model_validate(u) for u in users], "total": total, "page": page, "limit": limit}

@router.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db)):
    return UserResponse.model_validate(generic_update(db, User, user_id, data))

@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    db.delete(user)
    db.commit()
    return {"message": "User deleted"}

@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    return UserResponse.model_validate(user)

@router.get("/plans")
def list_plans(page: int = 1, limit: int = 20, db: Session = Depends(get_db)):
    query = db.query(Plan)
    total = query.count()
    items = query.order_by(Plan.price).offset((page - 1) * limit).limit(limit).all()
    return {"items": [PlanResponse.model_validate(p) for p in items], "total": total, "page": page, "limit": limit}

@router.post("/plans", response_model=PlanResponse)
def create_plan(data: PlanCreate, db: Session = Depends(get_db)):
    plan = Plan(**data.model_dump())
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan

@router.put("/plans/{plan_id}", response_model=PlanResponse)
def update_plan(plan_id: int, data: PlanCreate, db: Session = Depends(get_db)):
    return generic_update(db, Plan, plan_id, data)

@router.delete("/plans/{plan_id}")
def delete_plan(plan_id: int, db: Session = Depends(get_db)):
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(404, "Plan not found")
    db.delete(plan)
    db.commit()
    return {"message": "Plan deleted"}

@router.get("/orders")
def list_orders(page: int = 1, limit: int = 20, db: Session = Depends(get_db)):
    orders = db.query(Order).order_by(Order.created_at.desc()).offset((page-1)*limit).limit(limit).all()
    total = db.query(Order).count()
    return {
        "items": [{
            "id": o.id, "user_name": o.user.name if o.user else "N/A",
            "user_email": o.user.email if o.user else "N/A",
            "plan_name": o.plan.name if o.plan else "N/A",
            "amount": o.amount, "currency": o.currency,
            "payment_method": o.payment_method, "status": o.status,
            "created_at": o.created_at
        } for o in orders],
        "total": total, "page": page, "limit": limit
    }

@router.get("/settings")
def get_settings(db: Session = Depends(get_db)):
    settings = db.query(SiteSetting).all()
    return {s.key: s.value for s in settings}

@router.put("/settings/{key}")
def update_setting(key: str, value: dict, db: Session = Depends(get_db)):
    setting = db.query(SiteSetting).filter(SiteSetting.key == key).first()
    if not setting:
        setting = SiteSetting(key=key, value=value)
        db.add(setting)
    else:
        setting.value = value
    db.commit()
    return {"message": "Setting updated"}

@router.get("/messages")
def list_contact_messages(page: int = 1, limit: int = 20, db: Session = Depends(get_db)):
    msgs = db.query(ContactMessage).order_by(ContactMessage.created_at.desc()).offset((page-1)*limit).limit(limit).all()
    total = db.query(ContactMessage).count()
    return {"items": [{
        "id": m.id, "name": m.name, "email": m.email,
        "subject": m.subject, "message": m.message,
        "is_read": m.is_read, "created_at": m.created_at
    } for m in msgs], "total": total, "page": page, "limit": limit}

# === Analytics ===
@router.get("/analytics/overview")
def admin_analytics_overview(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = today_start - timedelta(days=7)
    month_ago = today_start - timedelta(days=30)
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    total_chats = db.query(Chat).count()
    active_chats = db.query(Chat).filter(Chat.status == "active").count()
    total_messages = db.query(Message).count()
    messages_today = db.query(Message).filter(Message.created_at >= today_start).count()
    messages_week = db.query(Message).filter(Message.created_at >= week_ago).count()
    total_revenue = db.query(func.sum(Order.amount)).filter(Order.status == "completed").scalar() or 0
    revenue_month = db.query(func.sum(Order.amount)).filter(
        Order.status == "completed", Order.created_at >= month_ago
    ).scalar() or 0
    broadcasts_total = db.query(Broadcast).count()
    campaigns_total = db.query(Campaign).count()
    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_chats": total_chats,
        "active_chats": active_chats,
        "total_messages": total_messages,
        "messages_today": messages_today,
        "messages_this_week": messages_week,
        "total_revenue": total_revenue,
        "revenue_this_month": revenue_month,
        "total_broadcasts": broadcasts_total,
        "total_campaigns": campaigns_total,
    }

@router.get("/analytics/orders")
def admin_order_analytics(db: Session = Depends(get_db)):
    from sqlalchemy import func as sqlfunc
    total = db.query(Order).count()
    completed = db.query(Order).filter(Order.status == "completed").count()
    pending = db.query(Order).filter(Order.status == "pending").count()
    failed = db.query(Order).filter(Order.status == "failed").count()
    total_revenue = db.query(sqlfunc.sum(Order.amount)).filter(Order.status == "completed").scalar() or 0
    by_plan = db.query(Plan.name, sqlfunc.count(Order.id), sqlfunc.sum(Order.amount)).join(
        Order, Plan.id == Order.plan_id, isouter=True
    ).filter(Order.status == "completed").group_by(Plan.name).all()
    return {
        "total_orders": total,
        "completed": completed,
        "pending": pending,
        "failed": failed,
        "total_revenue": total_revenue,
        "by_plan": [{"plan": p, "count": c, "revenue": float(r or 0)} for p, c, r in by_plan],
    }

# === Payment Endpoints ===
@router.post("/orders/{order_id}/create-payment-intent")
def create_payment_intent(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(404, "Order not found")
    from app.services.payment import create_stripe_payment_intent
    result = create_stripe_payment_intent(order)
    if not result:
        raise HTTPException(400, "Payment gateway not configured")
    db.commit()
    return result

@router.get("/reports/revenue")
def revenue_report(days: int = 30, db: Session = Depends(get_db)):
    from sqlalchemy import func as sqlfunc
    from datetime import datetime, timezone, timedelta
    start_date = datetime.now(timezone.utc) - timedelta(days=days)
    daily = db.query(
        sqlfunc.date(Order.created_at).label("date"),
        sqlfunc.count(Order.id).label("count"),
        sqlfunc.sum(Order.amount).label("revenue"),
    ).filter(Order.status == "completed", Order.created_at >= start_date).group_by(
        sqlfunc.date(Order.created_at)
    ).order_by(sqlfunc.date(Order.created_at)).all()
    return {
        "period_days": days,
        "daily": [{"date": str(d), "orders": c, "revenue": float(r or 0)} for d, c, r in daily],
        "total": db.query(sqlfunc.sum(Order.amount)).filter(
            Order.status == "completed", Order.created_at >= start_date
        ).scalar() or 0,
    }
