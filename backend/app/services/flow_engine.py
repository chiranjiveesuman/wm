from sqlalchemy.orm import Session
from app.models.user import User
from app.models.chat import Chat, Message
from app.models.contact import Contact
from app.models.flow import Flow
import json
import httpx
import re

NODE_TYPES = {
    "send_message": "send_message",
    "condition": "condition",
    "request_api": "request_api",
    "save_variable": "save_variable",
    "google_sheet": "google_sheet",
    "set_tag": "set_tag",
    "reset_flow": "reset_flow",
    "ai_response": "ai_response",
    "phonebook": "phonebook",
    "input": "input"
}

async def process_incoming_message(db: Session, user: User, chat: Chat, contact: Contact, message: Message):
    active_flows = db.query(Flow).filter(
        Flow.user_id == user.id,
        Flow.is_active == True
    ).all()

    for flow in active_flows:
        if flow.trigger == "message":
            nodes = flow.nodes or []
            edges = flow.edges or []
            if nodes:
                start_node = next((n for n in nodes if n.get("type") == "trigger" or n.get("id") == "start"), None)
                if start_node:
                    await execute_flow(db, user, chat, contact, message, flow, nodes, edges, start_node.get("id"))

async def execute_flow(db: Session, user: User, chat: Chat, contact: Contact,
                       message: Message, flow: Flow, nodes: list, edges: list, node_id: str, context: dict = None):
    if context is None:
        context = {}

    node = next((n for n in nodes if n.get("id") == node_id), None)
    if not node:
        return

    node_type = node.get("type", "")
    node_data = node.get("data", {})

    if node_type == "send_message":
        text = node_data.get("text", "")
        text = replace_variables(text, context, contact, message)
        await send_whatsapp_message(user, chat.contact.phone, text)
        next_id = get_next_node(node_id, edges)
        if next_id:
            await execute_flow(db, user, chat, contact, message, flow, nodes, edges, next_id, context)

    elif node_type == "condition":
        variable = node_data.get("variable", "message.content")
        operator = node_data.get("operator", "equals")
        value = node_data.get("value", "")
        actual_value = resolve_variable(variable, context, message)

        matched = False
        if operator == "equals":
            matched = str(actual_value).lower() == str(value).lower()
        elif operator == "contains":
            matched = str(value).lower() in str(actual_value).lower()
        elif operator == "regex":
            matched = bool(re.search(value, str(actual_value)))

        branches = node_data.get("branches", [])
        if matched:
            next_id = node_data.get("true_next") or get_branch_target(branches, "true")
        else:
            next_id = node_data.get("false_next") or get_branch_target(branches, "false")

        if next_id:
            await execute_flow(db, user, chat, contact, message, flow, nodes, edges, next_id, context)

    elif node_type == "request_api":
        url = node_data.get("url", "")
        method = node_data.get("method", "GET")
        headers = node_data.get("headers", {})
        body = node_data.get("body", {})
        var_name = node_data.get("save_variable", "")
        try:
            async with httpx.AsyncClient() as client:
                if method == "GET":
                    resp = await client.get(url, headers=headers)
                else:
                    resp = await client.post(url, json=body, headers=headers)
                if var_name:
                    context[var_name] = resp.json()
        except:
            pass
        next_id = get_next_node(node_id, edges)
        if next_id:
            await execute_flow(db, user, chat, contact, message, flow, nodes, edges, next_id, context)

    elif node_type == "ai_response":
        prompt = node_data.get("prompt", "")
        provider = node_data.get("provider", "openai")
        model = node_data.get("model", "gpt-3.5-turbo")
        prompt = replace_variables(prompt, context, contact, message)

        ai_text = await generate_ai_response(provider, model, prompt, user)
        if ai_text:
            await send_whatsapp_message(user, chat.contact.phone, ai_text)
        next_id = get_next_node(node_id, edges)
        if next_id:
            await execute_flow(db, user, chat, contact, message, flow, nodes, edges, next_id, context)

    elif node_type == "set_tag":
        tag = node_data.get("tag", "")
        if tag and tag not in (chat.tags or []):
            tags = chat.tags or []
            tags.append(tag)
            chat.tags = tags
            db.commit()
        next_id = get_next_node(node_id, edges)
        if next_id:
            await execute_flow(db, user, chat, contact, message, flow, nodes, edges, next_id, context)

    elif node_type == "input":
        var_name = node_data.get("variable", "user_input")
        context[var_name] = message.content
        next_id = get_next_node(node_id, edges)
        if next_id:
            await execute_flow(db, user, chat, contact, message, flow, nodes, edges, next_id, context)

def get_next_node(current_id: str, edges: list) -> str:
    for edge in edges:
        if edge.get("source") == current_id:
            return edge.get("target")
    return None

def get_branch_target(branches: list, branch_id: str) -> str:
    for branch in branches:
        if branch.get("id") == branch_id:
            return branch.get("target")
    return None

def replace_variables(text: str, context: dict, contact: Contact, message: Message) -> str:
    text = text.replace("{{contact.name}}", contact.name or "")
    text = text.replace("{{contact.phone}}", contact.phone or "")
    text = text.replace("{{message.content}}", message.content or "")
    for key, value in context.items():
        text = text.replace(f"{{{{{key}}}}}", str(value))
    return text

def resolve_variable(variable: str, context: dict, message: Message):
    if variable == "message.content":
        return message.content or ""
    if variable.startswith("context."):
        key = variable.split(".", 1)[1]
        return context.get(key, "")
    return context.get(variable, "")

async def send_whatsapp_message(user: User, to: str, text: str):
    if not user.whatsapp_phone_number_id or not user.whatsapp_access_token:
        return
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
            await client.post(url, json=payload, headers=headers)
    except:
        pass

async def generate_ai_response(provider: str, model: str, prompt: str, user: User) -> str:
    try:
        if provider == "openai":
            import openai
            from app.core.config import settings
            if not settings.OPENAI_API_KEY:
                return "AI response not configured"
            openai.api_key = settings.OPENAI_API_KEY
            resp = await openai.chat.completions.create(
                model=model, messages=[{"role": "user", "content": prompt}]
            )
            return resp.choices[0].message.content
        elif provider == "gemini":
            import google.generativeai as genai
            from app.core.config import settings
            if not settings.GEMINI_API_KEY:
                return "AI response not configured"
            genai.configure(api_key=settings.GEMINI_API_KEY)
            model = genai.GenerativeModel(model)
            resp = await model.generate_content_async(prompt)
            return resp.text
    except:
        return None
