from app.models.user import User
from app.models.contact import Contact
from app.models.chat import Chat, Message
from app.models.flow import Flow


def _webhook_payload(phone_number_id: str, from_number: str, text: str, msg_id: str = "wamid.test123"):
    return {
        "object": "whatsapp_business_account",
        "entry": [{
            "changes": [{
                "value": {
                    "metadata": {"phone_number_id": phone_number_id},
                    "messages": [{
                        "from": from_number,
                        "id": msg_id,
                        "type": "text",
                        "text": {"body": text},
                    }],
                }
            }]
        }]
    }


def test_webhook_ingests_message_and_creates_chat(client, db_session):
    user = User(name="WA User", email="wauser@example.com", password="x", role="user",
                is_active=True, whatsapp_phone_number_id="123456")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    resp = client.post("/api/whatsapp/webhook", json=_webhook_payload("123456", "15550001111", "hi there"))
    assert resp.status_code == 200

    contact = db_session.query(Contact).filter(Contact.phone == "15550001111").first()
    assert contact is not None

    chat = db_session.query(Chat).filter(Chat.contact_id == contact.id).first()
    assert chat is not None
    assert chat.channel == "whatsapp"
    assert chat.is_unread is True

    message = db_session.query(Message).filter(Message.chat_id == chat.id).first()
    assert message.content == "hi there"
    assert message.meta_message_id == "wamid.test123"


def test_webhook_unknown_phone_number_id_is_ignored(client, db_session):
    resp = client.post("/api/whatsapp/webhook", json=_webhook_payload("no-such-id", "15550001111", "hi"))
    assert resp.status_code == 200
    assert db_session.query(Contact).count() == 0


def test_webhook_triggers_active_flow(client, db_session):
    user = User(name="WA Flow User", email="waflowuser@example.com", password="x", role="user",
                is_active=True, whatsapp_phone_number_id="654321")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    nodes = [
        {"id": "start", "type": "condition", "data": {
            "variable": "message.content", "operator": "equals", "value": "hi there",
            "true_next": "tag_yes", "false_next": "tag_no"
        }},
        {"id": "tag_yes", "type": "set_tag", "data": {"tag": "greeted"}},
        {"id": "tag_no", "type": "set_tag", "data": {"tag": "unmatched"}},
    ]
    flow = Flow(user_id=user.id, name="Greeting Flow", trigger="message",
                nodes=nodes, edges=[], is_active=True)
    db_session.add(flow)
    db_session.commit()

    resp = client.post("/api/whatsapp/webhook", json=_webhook_payload("654321", "15559998888", "hi there"))
    assert resp.status_code == 200

    chat = db_session.query(Chat).join(Contact).filter(Contact.phone == "15559998888").first()
    assert chat is not None
    assert "greeted" in chat.tags
