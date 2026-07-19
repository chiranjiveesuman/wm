from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.contact import Contact
from app.models.chat import Chat, Message
from app.models.flow import Flow
from app.models.template import Template, Campaign
from app.models.order import Order, Webhook
from app.schemas.schemas import (
    ContactCreate, ContactResponse, FlowCreate, FlowResponse,
    TemplateCreate, TemplateResponse, CampaignCreate, CampaignResponse,
    WebhookCreate, WebhookResponse, DashboardStats,
    MessageSend, MessageResponse, ChatResponse
)

router = APIRouter(prefix="/api/user", tags=["User"])

def get_user_db(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return current_user, db

@router.get("/dashboard")
def user_dashboard(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    total_chats = db.query(Chat).filter(Chat.user_id == current_user.id).count()
    active_chats = db.query(Chat).filter(Chat.user_id == current_user.id, Chat.status == "active").count()
    resolved_chats = db.query(Chat).filter(Chat.user_id == current_user.id, Chat.status == "resolved").count()
    total_contacts = db.query(Contact).filter(Contact.user_id == current_user.id).count()
    total_campaigns = db.query(Campaign).filter(Campaign.user_id == current_user.id).count()
    total_flows = db.query(Flow).filter(Flow.user_id == current_user.id).count()
    total_templates = db.query(Template).filter(Template.user_id == current_user.id).count()
    today = datetime.utcnow().date()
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
@router.get("/contacts", response_model=List[ContactResponse])
def list_contacts(search: Optional[str] = None, page: int = 1, limit: int = 20, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Contact).filter(Contact.user_id == current_user.id)
    if search:
        query = query.filter(Contact.name.ilike(f"%{search}%") | Contact.phone.ilike(f"%{search}%"))
    contacts = query.order_by(Contact.created_at.desc()).offset((page-1)*limit).limit(limit).all()
    return contacts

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
    contact = db.query(Contact).filter(Contact.id == contact_id, Contact.user_id == current_user.id).first()
    if not contact:
        raise HTTPException(404, "Contact not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(contact, key, value)
    db.commit()
    db.refresh(contact)
    return contact

@router.delete("/contacts/{contact_id}")
def delete_contact(contact_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    contact = db.query(Contact).filter(Contact.id == contact_id, Contact.user_id == current_user.id).first()
    if not contact:
        raise HTTPException(404, "Contact not found")
    db.delete(contact)
    db.commit()
    return {"message": "Contact deleted"}

# === Chats / Inbox ===
@router.get("/chats", response_model=List[ChatResponse])
def list_chats(status: Optional[str] = None, page: int = 1, limit: int = 20, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Chat).filter(Chat.user_id == current_user.id)
    if status:
        query = query.filter(Chat.status == status)
    chats = query.order_by(Chat.updated_at.desc()).offset((page-1)*limit).limit(limit).all()
    result = []
    for chat in chats:
        last_msg = db.query(Message).filter(Message.chat_id == chat.id).order_by(Message.created_at.desc()).first()
        result.append(ChatResponse(
            id=chat.id, user_id=chat.user_id, contact_id=chat.contact_id,
            agent_id=chat.agent_id, status=chat.status, tags=chat.tags,
            is_unread=chat.is_unread, channel=chat.channel,
            contact=ContactResponse.model_validate(chat.contact) if chat.contact else None,
            last_message=MessageResponse.model_validate(last_msg) if last_msg else None,
            created_at=chat.created_at, updated_at=chat.updated_at
        ))
    return result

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
    chat.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(msg)
    return msg

@router.put("/chats/{chat_id}/status")
def update_chat_status(chat_id: int, status: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(404, "Chat not found")
    chat.status = status
    db.commit()
    return {"message": "Chat status updated"}

# === Flows ===
@router.get("/flows", response_model=List[FlowResponse])
def list_flows(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    flows = db.query(Flow).filter(Flow.user_id == current_user.id).order_by(Flow.created_at.desc()).all()
    return flows

@router.post("/flows", response_model=FlowResponse)
def create_flow(data: FlowCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    flow = Flow(user_id=current_user.id, **data.model_dump())
    db.add(flow)
    db.commit()
    db.refresh(flow)
    return flow

@router.put("/flows/{flow_id}", response_model=FlowResponse)
def update_flow(flow_id: int, data: FlowCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    flow = db.query(Flow).filter(Flow.id == flow_id, Flow.user_id == current_user.id).first()
    if not flow:
        raise HTTPException(404, "Flow not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(flow, key, value)
    db.commit()
    db.refresh(flow)
    return flow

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
@router.get("/templates", response_model=List[TemplateResponse])
def list_templates(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Template).filter(Template.user_id == current_user.id).order_by(Template.created_at.desc()).all()

@router.post("/templates", response_model=TemplateResponse)
def create_template(data: TemplateCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tmpl = Template(user_id=current_user.id, **data.model_dump())
    db.add(tmpl)
    db.commit()
    db.refresh(tmpl)
    return tmpl

@router.put("/templates/{template_id}", response_model=TemplateResponse)
def update_template(template_id: int, data: TemplateCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tmpl = db.query(Template).filter(Template.id == template_id, Template.user_id == current_user.id).first()
    if not tmpl:
        raise HTTPException(404, "Template not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(tmpl, key, value)
    db.commit()
    db.refresh(tmpl)
    return tmpl

@router.delete("/templates/{template_id}")
def delete_template(template_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tmpl = db.query(Template).filter(Template.id == template_id, Template.user_id == current_user.id).first()
    if not tmpl:
        raise HTTPException(404, "Template not found")
    db.delete(tmpl)
    db.commit()
    return {"message": "Template deleted"}

# === Campaigns ===
@router.get("/campaigns", response_model=List[CampaignResponse])
def list_campaigns(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Campaign).filter(Campaign.user_id == current_user.id).order_by(Campaign.created_at.desc()).all()

@router.post("/campaigns", response_model=CampaignResponse)
def create_campaign(data: CampaignCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    campaign = Campaign(user_id=current_user.id, **data.model_dump())
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign

@router.put("/campaigns/{campaign_id}", response_model=CampaignResponse)
def update_campaign(campaign_id: int, data: CampaignCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.user_id == current_user.id).first()
    if not campaign:
        raise HTTPException(404, "Campaign not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(campaign, key, value)
    db.commit()
    db.refresh(campaign)
    return campaign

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
    campaign.status = "sending"
    db.commit()
    return {"message": "Campaign started"}

# === Webhooks ===
@router.get("/webhooks", response_model=List[WebhookResponse])
def list_webhooks(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Webhook).filter(Webhook.user_id == current_user.id).all()

@router.post("/webhooks", response_model=WebhookResponse)
def create_webhook(data: WebhookCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wh = Webhook(user_id=current_user.id, **data.model_dump())
    db.add(wh)
    db.commit()
    db.refresh(wh)
    return wh

@router.put("/webhooks/{webhook_id}", response_model=WebhookResponse)
def update_webhook(webhook_id: int, data: WebhookCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wh = db.query(Webhook).filter(Webhook.id == webhook_id, Webhook.user_id == current_user.id).first()
    if not wh:
        raise HTTPException(404, "Webhook not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(wh, key, value)
    db.commit()
    db.refresh(wh)
    return wh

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
