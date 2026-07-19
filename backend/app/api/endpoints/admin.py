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
from app.schemas.schemas import (
    PlanCreate, PlanResponse, UserResponse, UserUpdate,
    DashboardStats, ContactResponse
)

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

@router.get("/users", response_model=List[UserResponse])
def list_users(search: Optional[str] = None, page: int = 1, limit: int = 20, db: Session = Depends(get_db)):
    query = db.query(User)
    if search:
        query = query.filter(User.name.ilike(f"%{search}%") | User.email.ilike(f"%{search}%"))
    users = query.order_by(User.created_at.desc()).offset((page-1)*limit).limit(limit).all()
    return [UserResponse.model_validate(u) for u in users]

@router.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(user, key, value)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)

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

@router.get("/plans", response_model=List[PlanResponse])
def list_plans(db: Session = Depends(get_db)):
    return db.query(Plan).order_by(Plan.price).all()

@router.post("/plans", response_model=PlanResponse)
def create_plan(data: PlanCreate, db: Session = Depends(get_db)):
    plan = Plan(**data.model_dump())
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan

@router.put("/plans/{plan_id}", response_model=PlanResponse)
def update_plan(plan_id: int, data: PlanCreate, db: Session = Depends(get_db)):
    plan = db.query(Plan).filter(Plan.id == plan_id).first()
    if not plan:
        raise HTTPException(404, "Plan not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(plan, key, value)
    db.commit()
    db.refresh(plan)
    return plan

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
