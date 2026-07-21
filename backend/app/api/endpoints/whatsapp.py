from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.chat import Chat, Message
from app.models.contact import Contact
from app.models.user import User
from datetime import datetime, timezone
import httpx
import json


class SendMessageRequest(BaseModel):
    phone_number_id: str
    to: str
    type: str = "text"
    content: Optional[str] = None
    access_token: str

router = APIRouter(prefix="/api/whatsapp", tags=["WhatsApp"])

@router.post("/webhook")
async def whatsapp_webhook(request: Request, db: Session = Depends(get_db)):
    body = await request.json()
    if "object" in body and body.get("entry"):
        for entry in body["entry"]:
            for change in entry.get("changes", []):
                value = change.get("value", {})
                messages = value.get("messages", [])
                metadata = value.get("metadata", {})
                phone_number_id = metadata.get("phone_number_id")

                user = db.query(User).filter(User.whatsapp_phone_number_id == phone_number_id).first()
                if not user:
                    continue

                for msg in messages:
                    from_number = msg.get("from")
                    msg_id = msg.get("id")
                    msg_type = msg.get("type", "text")
                    content = ""

                    if msg_type == "text":
                        content = msg.get("text", {}).get("body", "")
                    elif msg_type in ("image", "audio", "video", "document"):
                        content = msg.get(msg_type, {}).get("media", {}).get("link", "")
                    elif msg_type == "location":
                        loc = msg.get("location", {})
                        content = json.dumps(loc)
                    elif msg_type == "button":
                        content = msg.get("button", {}).get("text", "")
                    elif msg_type == "interactive":
                        interactive = msg.get("interactive", {})
                        if "button_reply" in interactive:
                            content = interactive["button_reply"].get("title", "")
                        elif "list_reply" in interactive:
                            content = interactive["list_reply"].get("title", "")

                    contact = db.query(Contact).filter(
                        Contact.user_id == user.id,
                        Contact.phone == from_number
                    ).first()
                    if not contact:
                        contact = Contact(user_id=user.id, phone=from_number, name=from_number)
                        db.add(contact)
                        db.commit()
                        db.refresh(contact)

                    chat = db.query(Chat).filter(
                        Chat.user_id == user.id,
                        Chat.contact_id == contact.id,
                        Chat.channel == "whatsapp"
                    ).first()
                    if not chat:
                        chat = Chat(
                            user_id=user.id, contact_id=contact.id,
                            channel="whatsapp", status="active",
                            meta_chat_id=from_number
                        )
                        db.add(chat)
                        db.commit()
                        db.refresh(chat)

                    db_msg = Message(
                        chat_id=chat.id, sender_type="contact",
                        sender_id=contact.id, content=content,
                        message_type=msg_type,
                        meta_message_id=msg_id
                    )
                    db.add(db_msg)
                    chat.is_unread = True
                    chat.updated_at = datetime.now(timezone.utc)
                    db.commit()

                    # Trigger flows
                    from app.services.flow_engine import process_incoming_message
                    await process_incoming_message(db, user, chat, contact, db_msg)

    return {"status": "ok"}

@router.get("/webhook")
async def verify_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")
    if mode == "subscribe" and token:
        return int(challenge)
    raise HTTPException(400, "Verification failed")

@router.post("/send-message")
async def send_whatsapp(data: SendMessageRequest, db: Session = Depends(get_db)):
    phone_number_id = data.phone_number_id
    to = data.to
    message_type = data.type
    content = data.content or ""
    access_token = data.access_token

    url = f"https://graph.facebook.com/v18.0/{phone_number_id}/messages"

    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
    }

    if message_type == "text":
        payload["type"] = "text"
        payload["text"] = {"body": content}
    elif message_type == "template":
        payload["type"] = "template"
        payload["template"] = content

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload, headers=headers)
        return response.json()
