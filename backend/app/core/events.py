"""Event bus contracts — Redis pub/sub with typed envelopes.

Channel naming:
  tenant:{tenant_id}:{domain}   e.g. tenant:42:chat
  user:{user_id}:{domain}       e.g. user:7:presence
  system:{domain}               e.g. system:billing
  global:{domain}               e.g. global:announcements

Every published message is a JSON EventEnvelope:
  {
    "id": "uuid4",
    "type": "message.sent",
    "version": 1,
    "timestamp": "ISO-8601",
    "tenant_id": 42 | null,
    "user_id": 7 | null,
    "source": "api|worker|webhook",
    "data": { ... }
  }
"""
from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Optional


# ── Event type catalog ──────────────────────────────────────────────────────

class EventType(str, Enum):
    # Messaging
    MESSAGE_SENT = "message.sent"
    MESSAGE_DELIVERED = "message.delivered"
    MESSAGE_READ = "message.read"
    MESSAGE_FAILED = "message.failed"
    # Chat lifecycle
    CHAT_NEW = "chat.new"
    CHAT_ASSIGNED = "chat.assigned"
    CHAT_RESOLVED = "chat.resolved"
    CHAT_REOPENED = "chat.reopened"
    # Campaigns / broadcasts
    CAMPAIGN_STARTED = "campaign.started"
    CAMPAIGN_COMPLETED = "campaign.completed"
    CAMPAIGN_FAILED = "campaign.failed"
    BROADCAST_PROGRESS = "broadcast.progress"
    BROADCAST_COMPLETED = "broadcast.completed"
    # Auth / users
    USER_REGISTERED = "user.registered"
    USER_VERIFIED = "user.verified"
    USER_INVITED = "user.invited"
    USER_PRESENCE = "user.presence"
    # Webhooks / system
    WEBHOOK_RECEIVED = "webhook.received"
    WEBHOOK_DISPATCHED = "webhook.dispatched"
    TENANT_CREATED = "tenant.created"
    # Billing
    ORDER_CREATED = "order.created"
    PAYMENT_SUCCEEDED = "payment.succeeded"
    PAYMENT_FAILED = "payment.failed"


# Backward-compatible string constants (used by existing workers)
EVENT_MESSAGE_SENT = EventType.MESSAGE_SENT.value
EVENT_MESSAGE_DELIVERED = EventType.MESSAGE_DELIVERED.value
EVENT_MESSAGE_READ = EventType.MESSAGE_READ.value
EVENT_CHAT_ASSIGNED = EventType.CHAT_ASSIGNED.value
EVENT_CHAT_RESOLVED = EventType.CHAT_RESOLVED.value
EVENT_CHAT_NEW = EventType.CHAT_NEW.value
EVENT_CAMPAIGN_COMPLETED = EventType.CAMPAIGN_COMPLETED.value
EVENT_BROADCAST_PROGRESS = EventType.BROADCAST_PROGRESS.value
EVENT_WEBHOOK_RECEIVED = EventType.WEBHOOK_RECEIVED.value
EVENT_USER_PRESENCE = EventType.USER_PRESENCE.value


# ── Envelope contract ───────────────────────────────────────────────────────

@dataclass
class EventEnvelope:
    type: str
    data: dict[str, Any]
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    version: int = 1
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    tenant_id: Optional[int] = None
    user_id: Optional[int] = None
    source: str = "api"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_json(cls, raw: str) -> "EventEnvelope":
        payload = json.loads(raw)
        return cls(
            id=payload.get("id", str(uuid.uuid4())),
            type=payload["type"],
            version=payload.get("version", 1),
            timestamp=payload.get("timestamp", datetime.now(timezone.utc).isoformat()),
            tenant_id=payload.get("tenant_id"),
            user_id=payload.get("user_id"),
            source=payload.get("source", "api"),
            data=payload.get("data") or {},
        )

    def validate(self) -> None:
        if not self.type:
            raise ValueError("EventEnvelope.type is required")
        if not isinstance(self.data, dict):
            raise ValueError("EventEnvelope.data must be a dict")
        if self.version < 1:
            raise ValueError("EventEnvelope.version must be >= 1")


# ── Channel builders ────────────────────────────────────────────────────────

def tenant_channel(tenant_id: int, domain: str = "events") -> str:
    return f"tenant:{tenant_id}:{domain}"


def user_channel(user_id: int, domain: str = "events") -> str:
    return f"user:{user_id}:{domain}"


def system_channel(domain: str = "events") -> str:
    return f"system:{domain}"


def chat_channel(chat_id: int) -> str:
    return f"chat:{chat_id}"


# ── Publish / subscribe ─────────────────────────────────────────────────────

_event_handlers: dict[str, list[Callable]] = {}


def publish_event(
    channel: str,
    event_type: str,
    data: dict[str, Any],
    *,
    tenant_id: Optional[int] = None,
    user_id: Optional[int] = None,
    source: str = "api",
) -> EventEnvelope:
    """Publish a typed EventEnvelope to a Redis channel.

    Falls back to local dispatch only when Redis is unavailable so unit tests
    and offline dev still exercise handlers.
    """
    if tenant_id is None:
        try:
            from app.core.tenant import get_current_tenant_id
            tenant_id = get_current_tenant_id()
        except Exception:
            pass

    envelope = EventEnvelope(
        type=event_type if isinstance(event_type, str) else getattr(event_type, "value", str(event_type)),
        data=data,
        tenant_id=tenant_id,
        user_id=user_id,
        source=source,
    )
    envelope.validate()

    try:
        from app.core.redis import get_redis
        r = get_redis()
        r.publish(channel, envelope.to_json())
    except Exception as exc:
        import sys
        print(f"Redis publish failed (channel={channel}, type={event_type}): {exc}", file=sys.stderr)

    dispatch_local(envelope.type, envelope.data)
    return envelope


def publish_typed(
    event_type: EventType,
    data: dict[str, Any],
    *,
    channel: Optional[str] = None,
    tenant_id: Optional[int] = None,
    user_id: Optional[int] = None,
    source: str = "api",
) -> EventEnvelope:
    """Publish using EventType enum; channel defaults to tenant or system."""
    if channel is None:
        if tenant_id is not None:
            channel = tenant_channel(tenant_id)
        else:
            channel = system_channel()
    return publish_event(
        channel,
        event_type.value,
        data,
        tenant_id=tenant_id,
        user_id=user_id,
        source=source,
    )


def subscribe_channel(channel: str) -> Any:
    from app.core.redis import get_redis
    r = get_redis()
    pubsub = r.pubsub()
    pubsub.subscribe(channel)
    return pubsub


def register_handler(event_type: str, handler: Callable) -> Callable:
    if event_type not in _event_handlers:
        _event_handlers[event_type] = []
    _event_handlers[event_type].append(handler)
    return handler


def unregister_handler(event_type: str, handler: Callable) -> None:
    _event_handlers.get(event_type, []).remove(handler)


def dispatch_local(event_type: str, data: dict[str, Any]) -> None:
    for handler in _event_handlers.get(event_type, []):
        try:
            handler(data)
        except Exception:
            continue


def listen_for_events(channel: str, pubsub: Any) -> None:
    """Blocking loop — decode envelopes and dispatch local handlers."""
    for message in pubsub.listen():
        if message["type"] != "message":
            continue
        try:
            raw = message["data"]
            if isinstance(raw, bytes):
                raw = raw.decode("utf-8")
            payload = json.loads(raw)
            if "data" in payload and "type" in payload:
                dispatch_local(payload["type"], payload["data"])
            else:
                dispatch_local(payload.get("type", "unknown"), payload)
        except (json.JSONDecodeError, KeyError, TypeError):
            continue
