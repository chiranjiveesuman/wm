from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from datetime import datetime, timezone
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.user import User
from app.models.chat import Chat, Message
from app.models.contact import Contact
from app.schemas.schemas import (
    MessageResponse, MessageSend, ChatResponse, ContactResponse
)

router = APIRouter(prefix="/api/agent", tags=["Agent"], dependencies=[Depends(require_role("agent"))])

@router.get("/assigned-chats")
def get_assigned_chats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chats = db.query(Chat).filter(Chat.agent_id == current_user.id).order_by(Chat.updated_at.desc()).all()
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
    return result

@router.get("/chats/{chat_id}/messages", response_model=List[MessageResponse])
def get_chat_messages(chat_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.agent_id == current_user.id).first()
    if not chat:
        raise HTTPException(404, "Chat not found or not assigned to you")
    return db.query(Message).filter(Message.chat_id == chat_id).order_by(Message.created_at).all()

@router.post("/chats/{chat_id}/send", response_model=MessageResponse)
def send_message(chat_id: int, data: MessageSend, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.agent_id == current_user.id).first()
    if not chat:
        raise HTTPException(404, "Chat not found or not assigned to you")
    msg = Message(
        chat_id=chat_id, sender_type="agent", sender_id=current_user.id,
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
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.agent_id == current_user.id).first()
    if not chat:
        raise HTTPException(404, "Chat not found or not assigned to you")
    chat.status = status
    db.commit()
    from app.api.endpoints.websocket import publish_chat_event
    publish_chat_event(chat_id, current_user.id, {
        "type": "status_update",
        "chat_id": chat_id,
        "status": status,
    })
    return {"message": "Status updated"}

@router.get("/dashboard")
def agent_dashboard(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    total_assigned = db.query(Chat).filter(Chat.agent_id == current_user.id).count()
    active_chats = db.query(Chat).filter(Chat.agent_id == current_user.id, Chat.status == "active").count()
    resolved_chats = db.query(Chat).filter(Chat.agent_id == current_user.id, Chat.status == "resolved").count()
    return {
        "total_assigned": total_assigned,
        "active_chats": active_chats,
        "resolved_chats": resolved_chats,
        "pending_chats": total_assigned - active_chats - resolved_chats
    }

@router.get("/contacts/{contact_id}", response_model=ContactResponse)
def get_contact(contact_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    chat = db.query(Chat).filter(Chat.agent_id == current_user.id, Chat.contact_id == contact_id).first()
    if not chat:
        raise HTTPException(404, "Contact not found")
    contact = db.query(Contact).filter(Contact.id == contact_id, Contact.user_id == chat.user_id).first()
    if not contact:
        raise HTTPException(404, "Contact not found")
    return contact
