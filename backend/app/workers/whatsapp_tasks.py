from app.core.celery_app import celery_app

@celery_app.task(bind=True, max_retries=3, default_retry_delay=30)
def send_whatsapp_async(self, user_id: int, to: str, text: str):
    from app.core.database import SessionLocal
    from app.models.user import User
    from app.services.whatsapp import send_whatsapp_message_sync
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"error": "User not found"}
        send_whatsapp_message_sync(user, to, text)
        return {"sent": True, "to": to}
    except Exception as exc:
        raise self.retry(exc=exc)
    finally:
        db.close()
