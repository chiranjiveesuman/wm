from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.core.events import publish_event, EVENT_BROADCAST_PROGRESS

@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_broadcast(self, broadcast_id: int):
    from app.models.broadcast import Broadcast
    from app.services.whatsapp import send_whatsapp_message_sync
    db = SessionLocal()
    try:
        broadcast = db.query(Broadcast).filter(Broadcast.id == broadcast_id).first()
        if not broadcast:
            return {"error": "Broadcast not found"}
        broadcast.status = "sending"
        db.commit()
        recipients = broadcast.recipient_list or []
        total = len(recipients)
        sent = 0
        failed = 0
        for i, recipient in enumerate(recipients):
            try:
                send_whatsapp_message_sync(broadcast.user, recipient["phone"], broadcast.message_content)
                sent += 1
            except Exception:
                failed += 1
            if i % 10 == 0:
                publish_event("broadcast", EVENT_BROADCAST_PROGRESS, {
                    "broadcast_id": broadcast_id,
                    "sent": sent,
                    "failed": failed,
                    "total": total,
                })
        broadcast.status = "completed" if failed == 0 else "partial"
        broadcast.sent_count = sent
        broadcast.failed_count = failed
        db.commit()
        return {"sent": sent, "failed": failed, "total": total}
    except Exception as exc:
        db.rollback()
        raise self.retry(exc=exc)
    finally:
        db.close()

@celery_app.task
def retry_failed_broadcasts():
    from app.models.broadcast import Broadcast
    db = SessionLocal()
    try:
        failed = db.query(Broadcast).filter(
            Broadcast.status == "partial",
            Broadcast.is_active == True,
        ).all()
        for b in failed:
            send_broadcast.delay(b.id)
        return {"retried": len(failed)}
    finally:
        db.close()
