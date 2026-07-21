from app.core.events import (
    EventEnvelope,
    EventType,
    publish_event,
    publish_typed,
    register_handler,
    tenant_channel,
    user_channel,
    system_channel,
    chat_channel,
)


def test_envelope_roundtrip():
    env = EventEnvelope(type=EventType.MESSAGE_SENT.value, data={"chat_id": 1}, tenant_id=9)
    env.validate()
    raw = env.to_json()
    back = EventEnvelope.from_json(raw)
    assert back.type == "message.sent"
    assert back.data["chat_id"] == 1
    assert back.tenant_id == 9
    assert back.version == 1
    assert back.id


def test_channel_naming():
    assert tenant_channel(5, "chat") == "tenant:5:chat"
    assert user_channel(3) == "user:3:events"
    assert system_channel("billing") == "system:billing"
    assert chat_channel(99) == "chat:99"


def test_publish_dispatches_local_handler():
    seen = []

    def handler(data):
        seen.append(data)

    register_handler(EventType.BROADCAST_PROGRESS.value, handler)
    publish_event(
        tenant_channel(1),
        EventType.BROADCAST_PROGRESS.value,
        {"pct": 50},
        tenant_id=1,
        source="worker",
    )
    assert seen and seen[-1]["pct"] == 50


def test_publish_typed_defaults_channel():
    env = publish_typed(EventType.USER_REGISTERED, {"user_id": 1}, user_id=1)
    assert env.type == "user.registered"
    assert env.user_id == 1
