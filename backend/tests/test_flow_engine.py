from app.models.user import User
from app.models.contact import Contact
from app.models.chat import Chat, Message
from app.models.flow import Flow
from app.services.flow_engine import execute_flow


def _seed_user_contact_chat(db_session):
    user = User(name="Flow User", email="flowuser@example.com", password="x", role="user", is_active=True)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    contact = Contact(user_id=user.id, phone="15551234567", name="Contact")
    db_session.add(contact)
    db_session.commit()
    db_session.refresh(contact)

    chat = Chat(user_id=user.id, contact_id=contact.id, channel="whatsapp", status="active", tags=[])
    db_session.add(chat)
    db_session.commit()
    db_session.refresh(chat)

    message = Message(chat_id=chat.id, sender_type="contact", content="hello", message_type="text")
    db_session.add(message)
    db_session.commit()
    db_session.refresh(message)

    return user, contact, chat, message


async def test_condition_node_true_branch_tags_chat(db_session):
    user, contact, chat, message = _seed_user_contact_chat(db_session)

    nodes = [
        {"id": "cond1", "type": "condition", "data": {
            "variable": "message.content", "operator": "equals", "value": "hello",
            "true_next": "tag_yes", "false_next": "tag_no"
        }},
        {"id": "tag_yes", "type": "set_tag", "data": {"tag": "matched"}},
        {"id": "tag_no", "type": "set_tag", "data": {"tag": "not-matched"}},
    ]
    edges = []
    flow = Flow(user_id=user.id, name="Test Flow", trigger="message", nodes=nodes, edges=edges)
    db_session.add(flow)
    db_session.commit()

    await execute_flow(db_session, user, chat, contact, message, flow, nodes, edges, "cond1")

    db_session.refresh(chat)
    assert "matched" in chat.tags
    assert "not-matched" not in chat.tags


async def test_condition_node_false_branch_tags_chat(db_session):
    user, contact, chat, message = _seed_user_contact_chat(db_session)

    nodes = [
        {"id": "cond1", "type": "condition", "data": {
            "variable": "message.content", "operator": "equals", "value": "goodbye",
            "true_next": "tag_yes", "false_next": "tag_no"
        }},
        {"id": "tag_yes", "type": "set_tag", "data": {"tag": "matched"}},
        {"id": "tag_no", "type": "set_tag", "data": {"tag": "not-matched"}},
    ]
    edges = []
    flow = Flow(user_id=user.id, name="Test Flow 2", trigger="message", nodes=nodes, edges=edges)
    db_session.add(flow)
    db_session.commit()

    await execute_flow(db_session, user, chat, contact, message, flow, nodes, edges, "cond1")

    db_session.refresh(chat)
    assert "not-matched" in chat.tags
    assert "matched" not in chat.tags


async def test_input_node_stores_message_content_in_context(db_session):
    user, contact, chat, message = _seed_user_contact_chat(db_session)

    nodes = [{"id": "in1", "type": "input", "data": {"variable": "captured"}}]
    edges = []
    flow = Flow(user_id=user.id, name="Test Flow 3", trigger="message", nodes=nodes, edges=edges)
    db_session.add(flow)
    db_session.commit()

    context = {}
    await execute_flow(db_session, user, chat, contact, message, flow, nodes, edges, "in1", context)

    assert context["captured"] == "hello"
