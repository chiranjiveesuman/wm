from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta, timezone
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.department import Department
from app.core.redis import get_redis
from app.models.user import User
from app.models.contact import Contact
from app.models.chat import Chat, Message
from app.models.flow import Flow
from app.models.template import Template, Campaign
from app.models.order import Order, Webhook
from app.models.broadcast import Broadcast
from app.schemas.schemas import (
    ContactCreate, ContactResponse, FlowCreate, FlowResponse,
    TemplateCreate, TemplateResponse, CampaignCreate, CampaignResponse,
    WebhookCreate, WebhookResponse, DashboardStats, BroadcastCreate, BroadcastResponse,
    MessageSend, MessageResponse, ChatResponse
)
from app.utils import generic_update

router = APIRouter(prefix="/api/user", tags=["User"])

@router.get("/dashboard")
def user_dashboard(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    total_chats = db.query(Chat).filter(Chat.user_id == current_user.id).count()
    active_chats = db.query(Chat).filter(Chat.user_id == current_user.id, Chat.status == "active").count()
    resolved_chats = db.query(Chat).filter(Chat.user_id == current_user.id, Chat.status == "resolved").count()
    total_contacts = db.query(Contact).filter(Contact.user_id == current_user.id).count()
    total_campaigns = db.query(Campaign).filter(Campaign.user_id == current_user.id).count()
    total_flows = db.query(Flow).filter(Flow.user_id == current_user.id).count()
    total_templates = db.query(Template).filter(Template.user_id == current_user.id).count()
    today = datetime.now(timezone.utc).date()
    messages_today = db.query(Message).join(Chat).filter(
        Chat.user_id == current_user.id,
        func.date(Message.created_at) == today
    ).count()
    return DashboardStats(
        total_chats=total_chats, active_chats=active_chats,
        resolved_chats=resolved_chats, total_contacts=total_contacts,
        total_campaigns=total_campaigns, total_templates=total_templates,
        total_flows=total_flows, messages_sent_today=messages_today
    )

# === Contacts ===
@router.get("/contacts")
def list_contacts(search: Optional[str] = None, page: int = 1, limit: int = 20, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Contact).filter(Contact.user_id == current_user.id)
    if search:
        query = query.filter(Contact.name.ilike(f"%{search}%") | Contact.phone.ilike(f"%{search}%"))
    total = query.count()
    contacts = query.order_by(Contact.created_at.desc()).offset((page-1)*limit).limit(limit).all()
    return {"items": contacts, "total": total, "page": page, "limit": limit}

@router.post("/contacts", response_model=ContactResponse)
def create_contact(data: ContactCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    existing = db.query(Contact).filter(Contact.user_id == current_user.id, Contact.phone == data.phone).first()
    if existing:
        raise HTTPException(400, "Contact with this phone already exists")
    contact = Contact(user_id=current_user.id, **data.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact

@router.put("/contacts/{contact_id}", response_model=ContactResponse)
def update_contact(contact_id: int, data: ContactCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return generic_update(db, Contact, contact_id, data, Contact.user_id == current_user.id)

@router.delete("/contacts/{contact_id}")
def delete_contact(contact_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    contact = db.query(Contact).filter(Contact.id == contact_id, Contact.user_id == current_user.id).first()
    if not contact:
        raise HTTPException(404, "Contact not found")
    db.delete(contact)
    db.commit()
    return {"message": "Contact deleted"}

# === Chats / Inbox ===
@router.get("/chats")
def list_chats(status: Optional[str] = None, page: int = 1, limit: int = 20, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Chat).filter(Chat.user_id == current_user.id)
    if status:
        query = query.filter(Chat.status == status)
    total = query.count()
    chats = query.order_by(Chat.updated_at.desc()).offset((page-1)*limit).limit(limit).all()
    chat_ids = [c.id for c in chats]
    last_msg_subq = db.query(
        Message.chat_id,
        func.max(Message.id).label("max_id")
    ).filter(Message.chat_id.in_(chat_ids)).group_by(Message.chat_id).subquery() if chat_ids else None
    last_messages = db.query(Message).filter(
        Message.id == last_msg_subq.c.max_id
    ).all() if last_msg_subq is not None else []
    last_msg_map = {m.chat_id: m for m in last_messages}
    result = []
    for chat in chats:
        last_msg = last_msg_map.get(chat.id)
        result.append(ChatResponse(
            id=chat.id, user_id=chat.user_id, contact_id=chat.contact_id,
            agent_id=chat.agent_id, status=chat.status, tags=chat.tags,
            is_unread=chat.is_unread, channel=chat.channel,
            contact=ContactResponse.model_validate(chat.contact) if chat.contact else None,
            last_message=MessageResponse.model_validate(last_msg) if last_msg else None,
            created_at=chat.created_at, updated_at=chat.updated_at
        ))
    return {"items": result, "total": total, "page": page, "limit": limit}

@router.get("/chats/{chat_id}/messages", response_model=List[MessageResponse])
def get_chat_messages(chat_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(404, "Chat not found")
    messages = db.query(Message).filter(Message.chat_id == chat_id).order_by(Message.created_at).all()
    return messages

@router.post("/chats/{chat_id}/send", response_model=MessageResponse)
def send_message(chat_id: int, data: MessageSend, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(404, "Chat not found")
    msg = Message(
        chat_id=chat_id, sender_type="user", sender_id=current_user.id,
        content=data.content, message_type=data.message_type, media_url=data.media_url
    )
    db.add(msg)
    chat.is_unread = True
    chat.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(msg)
    from app.api.endpoints.websocket import publish_chat_event
    publish_chat_event(chat_id, current_user.id, {
        "type": "new_message",
        "chat_id": chat_id,
        "message": MessageResponse.model_validate(msg).model_dump(),
    })
    return msg

@router.put("/chats/{chat_id}/status")
def update_chat_status(chat_id: int, status: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(404, "Chat not found")
    chat.status = status
    db.commit()
    from app.api.endpoints.websocket import publish_chat_event
    publish_chat_event(chat_id, current_user.id, {
        "type": "status_update",
        "chat_id": chat_id,
        "status": status,
    })
    return {"message": "Chat status updated"}

# === Flows ===
@router.get("/flows")
def list_flows(
    page: int = 1,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Flow).filter(Flow.user_id == current_user.id)
    total = query.count()
    items = query.order_by(Flow.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {"items": [FlowResponse.model_validate(f) for f in items], "total": total, "page": page, "limit": limit}

@router.post("/flows", response_model=FlowResponse)
def create_flow(data: FlowCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    flow = Flow(user_id=current_user.id, **data.model_dump())
    db.add(flow)
    db.commit()
    db.refresh(flow)
    return flow

@router.put("/flows/{flow_id}", response_model=FlowResponse)
def update_flow(flow_id: int, data: FlowCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return generic_update(db, Flow, flow_id, data, Flow.user_id == current_user.id)

@router.delete("/flows/{flow_id}")
def delete_flow(flow_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    flow = db.query(Flow).filter(Flow.id == flow_id, Flow.user_id == current_user.id).first()
    if not flow:
        raise HTTPException(404, "Flow not found")
    db.delete(flow)
    db.commit()
    return {"message": "Flow deleted"}

@router.put("/flows/{flow_id}/toggle")
def toggle_flow(flow_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    flow = db.query(Flow).filter(Flow.id == flow_id, Flow.user_id == current_user.id).first()
    if not flow:
        raise HTTPException(404, "Flow not found")
    flow.is_active = not flow.is_active
    db.commit()
    return {"is_active": flow.is_active}

# === Templates ===
@router.get("/templates")
def list_templates(
    page: int = 1,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Template).filter(Template.user_id == current_user.id)
    total = query.count()
    items = query.order_by(Template.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {"items": [TemplateResponse.model_validate(t) for t in items], "total": total, "page": page, "limit": limit}

@router.post("/templates", response_model=TemplateResponse)
def create_template(data: TemplateCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tmpl = Template(user_id=current_user.id, **data.model_dump())
    db.add(tmpl)
    db.commit()
    db.refresh(tmpl)
    return tmpl

@router.put("/templates/{template_id}", response_model=TemplateResponse)
def update_template(template_id: int, data: TemplateCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return generic_update(db, Template, template_id, data, Template.user_id == current_user.id)

@router.delete("/templates/{template_id}")
def delete_template(template_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tmpl = db.query(Template).filter(Template.id == template_id, Template.user_id == current_user.id).first()
    if not tmpl:
        raise HTTPException(404, "Template not found")
    db.delete(tmpl)
    db.commit()
    return {"message": "Template deleted"}

# === Campaigns ===
@router.get("/campaigns")
def list_campaigns(
    page: int = 1,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Campaign).filter(Campaign.user_id == current_user.id)
    total = query.count()
    items = query.order_by(Campaign.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {"items": [CampaignResponse.model_validate(c) for c in items], "total": total, "page": page, "limit": limit}

@router.post("/campaigns", response_model=CampaignResponse)
def create_campaign(data: CampaignCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    campaign = Campaign(user_id=current_user.id, **data.model_dump())
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign

@router.put("/campaigns/{campaign_id}", response_model=CampaignResponse)
def update_campaign(campaign_id: int, data: CampaignCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return generic_update(db, Campaign, campaign_id, data, Campaign.user_id == current_user.id)

@router.delete("/campaigns/{campaign_id}")
def delete_campaign(campaign_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.user_id == current_user.id).first()
    if not campaign:
        raise HTTPException(404, "Campaign not found")
    db.delete(campaign)
    db.commit()
    return {"message": "Campaign deleted"}

@router.post("/campaigns/{campaign_id}/send")
def send_campaign(campaign_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.user_id == current_user.id).first()
    if not campaign:
        raise HTTPException(404, "Campaign not found")
    campaign.status = "queued"
    db.commit()
    from app.workers.campaign import send_campaign as send_campaign_task
    send_campaign_task.delay(campaign_id)
    return {"message": "Campaign queued", "campaign_id": campaign_id}

# === Webhooks ===
@router.get("/webhooks")
def list_webhooks(
    page: int = 1,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Webhook).filter(Webhook.user_id == current_user.id)
    total = query.count()
    items = query.order_by(Webhook.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {"items": [WebhookResponse.model_validate(w) for w in items], "total": total, "page": page, "limit": limit}

@router.post("/webhooks", response_model=WebhookResponse)
def create_webhook(data: WebhookCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wh = Webhook(user_id=current_user.id, **data.model_dump())
    db.add(wh)
    db.commit()
    db.refresh(wh)
    return wh

@router.put("/webhooks/{webhook_id}", response_model=WebhookResponse)
def update_webhook(webhook_id: int, data: WebhookCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return generic_update(db, Webhook, webhook_id, data, Webhook.user_id == current_user.id)

@router.post("/webhooks/{webhook_id}/toggle")
def toggle_webhook(webhook_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wh = db.query(Webhook).filter(Webhook.id == webhook_id, Webhook.user_id == current_user.id).first()
    if not wh:
        raise HTTPException(404, "Webhook not found")
    wh.is_active = not wh.is_active
    db.commit()
    return {"is_active": wh.is_active}

@router.delete("/webhooks/{webhook_id}")
def delete_webhook(webhook_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wh = db.query(Webhook).filter(Webhook.id == webhook_id, Webhook.user_id == current_user.id).first()
    if not wh:
        raise HTTPException(404, "Webhook not found")
    db.delete(wh)
    db.commit()
    return {"message": "Webhook deleted"}

# === Broadcasts ===
@router.get("/broadcasts")
def list_broadcasts(
    page: int = 1,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Broadcast).filter(Broadcast.user_id == current_user.id)
    total = query.count()
    items = query.order_by(Broadcast.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {"items": [BroadcastResponse.model_validate(b) for b in items], "total": total, "page": page, "limit": limit}

@router.post("/broadcasts", response_model=BroadcastResponse)
def create_broadcast(data: BroadcastCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = Broadcast(user_id=current_user.id, **data.model_dump())
    db.add(b)
    db.commit()
    db.refresh(b)
    return b

@router.put("/broadcasts/{broadcast_id}", response_model=BroadcastResponse)
def update_broadcast(broadcast_id: int, data: BroadcastCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return generic_update(db, Broadcast, broadcast_id, data, Broadcast.user_id == current_user.id)

@router.delete("/broadcasts/{broadcast_id}")
def delete_broadcast(broadcast_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = db.query(Broadcast).filter(Broadcast.id == broadcast_id, Broadcast.user_id == current_user.id).first()
    if not b:
        raise HTTPException(404, "Broadcast not found")
    db.delete(b)
    db.commit()
    return {"message": "Broadcast deleted"}

@router.post("/broadcasts/{broadcast_id}/send")
def send_broadcast(broadcast_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = db.query(Broadcast).filter(Broadcast.id == broadcast_id, Broadcast.user_id == current_user.id).first()
    if not b:
        raise HTTPException(404, "Broadcast not found")
    b.status = "queued"
    b.total_recipients = len(b.recipient_list or [])
    db.commit()
    from app.workers.broadcast import send_broadcast as send_broadcast_task
    send_broadcast_task.delay(broadcast_id)
    return {"message": "Broadcast queued", "broadcast_id": broadcast_id}

@router.post("/broadcasts/{broadcast_id}/cancel")
def cancel_broadcast(broadcast_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    b = db.query(Broadcast).filter(Broadcast.id == broadcast_id, Broadcast.user_id == current_user.id).first()
    if not b:
        raise HTTPException(404, "Broadcast not found")
    b.status = "cancelled"
    b.is_active = False
    db.commit()
    return {"message": "Broadcast cancelled"}

# === Analytics ===
@router.get("/analytics/campaigns")
def campaign_analytics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    campaigns = db.query(Campaign).filter(Campaign.user_id == current_user.id).all()
    total = len(campaigns)
    sent = sum(c.sent_count for c in campaigns)
    failed = sum(c.failed_count for c in campaigns)
    delivered = sum(c.delivered_count for c in campaigns)
    read = sum(c.read_count for c in campaigns)
    replied = sum(c.replied_count for c in campaigns)
    by_status = {}
    for c in campaigns:
        by_status[c.status] = by_status.get(c.status, 0) + 1
    return {
        "total_campaigns": total,
        "total_sent": sent,
        "total_failed": failed,
        "total_delivered": delivered,
        "total_read": read,
        "total_replied": replied,
        "by_status": by_status,
        "campaigns": [
            {
                "id": c.id,
                "name": c.name,
                "status": c.status,
                "sent": c.sent_count,
                "failed": c.failed_count,
                "delivered": c.delivered_count,
                "read": c.read_count,
                "replied": c.replied_count,
                "total": c.total_contacts,
                "created_at": c.created_at.isoformat() if c.created_at else None,
            }
            for c in campaigns
        ],
    }

@router.get("/analytics/broadcasts")
def broadcast_analytics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    broadcasts = db.query(Broadcast).filter(Broadcast.user_id == current_user.id).all()
    total = len(broadcasts)
    sent = sum(b.sent_count for b in broadcasts)
    failed = sum(b.failed_count for b in broadcasts)
    delivered = sum(b.delivered_count for b in broadcasts)
    by_status = {}
    for b in broadcasts:
        by_status[b.status] = by_status.get(b.status, 0) + 1
    return {
        "total_broadcasts": total,
        "total_sent": sent,
        "total_failed": failed,
        "total_delivered": delivered,
        "by_status": by_status,
        "broadcasts": [
            {
                "id": b.id,
                "name": b.name,
                "status": b.status,
                "sent": b.sent_count,
                "failed": b.failed_count,
                "delivered": b.delivered_count,
                "total": b.total_recipients,
                "created_at": b.created_at.isoformat() if b.created_at else None,
            }
            for b in broadcasts
        ],
    }

@router.get("/analytics/overview")
def overview_analytics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = today_start - timedelta(days=7)
    month_ago = today_start - timedelta(days=30)
    messages_today = db.query(Message).filter(
        Message.chat_id.in_(db.query(Chat.id).filter(Chat.user_id == current_user.id)),
        Message.created_at >= today_start
    ).count()
    messages_week = db.query(Message).filter(
        Message.chat_id.in_(db.query(Chat.id).filter(Chat.user_id == current_user.id)),
        Message.created_at >= week_ago
    ).count()
    messages_month = db.query(Message).filter(
        Message.chat_id.in_(db.query(Chat.id).filter(Chat.user_id == current_user.id)),
        Message.created_at >= month_ago
    ).count()
    new_chats_today = db.query(Chat).filter(
        Chat.user_id == current_user.id,
        Chat.created_at >= today_start
    ).count()
    return {
        "messages_today": messages_today,
        "messages_this_week": messages_week,
        "messages_this_month": messages_month,
        "new_chats_today": new_chats_today,
    }


@router.post("/presence")
def update_presence(current_user: User = Depends(get_current_user)):
    try:
        r = get_redis()
        r.setex(f"presence:user:{current_user.id}", 60, "online")
    except Exception:
        pass
    return {"status": "online"}


@router.get("/presence/{user_id}")
def get_user_presence(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    try:
        r = get_redis()
        is_online = r.get(f"presence:user:{user_id}") is not None
    except Exception:
        is_online = False
    return {"user_id": user_id, "is_online": is_online, "name": user.name}


@router.get("/online-users")
def list_online_users(db: Session = Depends(get_db)):
    try:
        r = get_redis()
        keys = r.scan_iter(match="presence:user:*")
        online_ids = [int(k.decode().split(":")[2]) for k in keys]
    except Exception:
        online_ids = []
    if not online_ids:
        return {"items": []}
    users = db.query(User).filter(User.id.in_(online_ids)).all()
    return {
        "items": [{"id": u.id, "name": u.name, "email": u.email, "role": u.role} for u in users]
    }


@router.get("/departments")
def list_departments(db: Session = Depends(get_db)):
    depts = db.query(Department).filter(Department.is_active == True).order_by(Department.name).all()
    return {"items": [{"id": d.id, "name": d.name, "description": d.description} for d in depts]}
