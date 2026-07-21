import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_token
from app.core.redis import get_redis
from app.models.user import User

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active: dict[int, list[WebSocket]] = {}

    async def connect(self, user_id: int, ws: WebSocket):
        await ws.accept()
        if user_id not in self.active:
            self.active[user_id] = []
        self.active[user_id].append(ws)

    def disconnect(self, user_id: int, ws: WebSocket):
        if user_id in self.active:
            self.active[user_id] = [w for w in self.active[user_id] if w != ws]
            if not self.active[user_id]:
                del self.active[user_id]

    async def send_to_user(self, user_id: int, message: dict):
        if user_id in self.active:
            for ws in self.active[user_id]:
                try:
                    await ws.send_json(message)
                except Exception:
                    pass

    async def broadcast(self, message: dict):
        for user_id in list(self.active.keys()):
            await self.send_to_user(user_id, message)

manager = ConnectionManager()

@router.websocket("/ws/chat")
async def chat_websocket(ws: WebSocket, token: str = "", db: Session = Depends(get_db)):
    try:
        payload = decode_token(token)
        user_id = int(payload.get("sub"))
        user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
        if not user:
            await ws.close(code=4001)
            return
    except Exception:
        await ws.close(code=4001)
        return

    await manager.connect(user_id, ws)
    r = get_redis()
    pubsub = r.pubsub()
    chat_channels = [f"user:{user_id}", f"chat:global"]

    for ch in chat_channels:
        pubsub.subscribe(ch)

    try:
        while True:
            data = await ws.receive_text()
            try:
                msg = json.loads(data)
                msg_type = msg.get("type", "")
                if msg_type == "ping":
                    await ws.send_json({"type": "pong"})
                elif msg_type == "typing":
                    chat_id = msg.get("chat_id")
                    await manager.send_to_user(user_id, {
                        "type": "typing",
                        "chat_id": chat_id,
                        "user_id": user_id,
                    })
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(user_id, ws)
        for ch in chat_channels:
            pubsub.unsubscribe(ch)
        pubsub.close()

def publish_chat_event(chat_id: int, user_id: int, event: dict):
    r = get_redis()
    r.publish(f"user:{user_id}", json.dumps(event))
    r.publish("chat:global", json.dumps(event))
