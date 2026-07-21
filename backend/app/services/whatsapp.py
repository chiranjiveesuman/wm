import httpx
from app.models.user import User
from typing import Optional

async def send_whatsapp_message(user: User, to: str, text: str) -> Optional[dict]:
    if not user.whatsapp_phone_number_id or not user.whatsapp_access_token:
        return None
    url = f"https://graph.facebook.com/v18.0/{user.whatsapp_phone_number_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {"body": text}
    }
    headers = {
        "Authorization": f"Bearer {user.whatsapp_access_token}",
        "Content-Type": "application/json"
    }
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json=payload, headers=headers)
            return resp.json()
    except Exception:
        return None

def send_whatsapp_message_sync(user: User, to: str, text: str) -> Optional[dict]:
    if not user.whatsapp_phone_number_id or not user.whatsapp_access_token:
        return None
    url = f"https://graph.facebook.com/v18.0/{user.whatsapp_phone_number_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "text",
        "text": {"body": text}
    }
    headers = {
        "Authorization": f"Bearer {user.whatsapp_access_token}",
        "Content-Type": "application/json"
    }
    try:
        with httpx.Client() as client:
            resp = client.post(url, json=payload, headers=headers)
            return resp.json()
    except Exception:
        return None

async def send_whatsapp_template(user: User, to: str, template_name: str, language: str = "en", components: Optional[list] = None) -> Optional[dict]:
    if not user.whatsapp_phone_number_id or not user.whatsapp_access_token:
        return None
    url = f"https://graph.facebook.com/v18.0/{user.whatsapp_phone_number_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": language},
        }
    }
    if components:
        payload["template"]["components"] = components
    headers = {
        "Authorization": f"Bearer {user.whatsapp_access_token}",
        "Content-Type": "application/json"
    }
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json=payload, headers=headers)
            return resp.json()
    except Exception:
        return None
