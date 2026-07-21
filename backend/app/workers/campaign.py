from datetime import datetime, timezone
from app.core.celery_app import celery_app
from app.core.database import SessionLocal
from app.core.events import publish_event, EVENT_CAMPAIGN_COMPLETED

@celery_app.task(bind=True, max_retries=3, default_retry_delay=120)
def send_campaign(self, campaign_id: int):
    from app.models.template import Campaign
    from app.models.contact import Contact
    from app.services.whatsapp import send_whatsapp_message_sync
    db = SessionLocal()
    try:
        campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
        if not campaign:
            return {"error": "Campaign not found"}
        campaign.status = "sending"
        db.commit()
        template = campaign.template
        contacts = db.query(Contact).filter(Contact.user_id == campaign.user_id).all()
        if not contacts:
            campaign.status = "completed"
            campaign.sent_count = 0
            db.commit()
            return {"sent": 0}
        sent = 0
        failed = 0
        for contact in contacts:
            try:
                body = template.body_content if template else campaign.name
                if campaign.variables:
                    for key, val in campaign.variables.items():
                        body = body.replace(f"{{{{{key}}}}}", str(val))
                send_whatsapp_message_sync(campaign.user, contact.phone, body)
                sent += 1
            except Exception:
                failed += 1
        campaign.status = "completed" if failed == 0 else "partial"
        campaign.sent_count = sent
        campaign.failed_count = failed
        campaign.delivered_count = sent
        db.commit()
        publish_event("campaign", EVENT_CAMPAIGN_COMPLETED, {
            "campaign_id": campaign_id,
            "sent": sent,
            "failed": failed,
        })
        return {"sent": sent, "failed": failed}
    except Exception as exc:
        db.rollback()
        raise self.retry(exc=exc)
    finally:
        db.close()

@celery_app.task
def process_scheduled_campaigns():
    db = SessionLocal()
    try:
        from app.models.template import Campaign
        now = datetime.now(timezone.utc)
        due = db.query(Campaign).filter(
            Campaign.status == "scheduled",
            Campaign.scheduled_at <= now,
        ).all()
        for c in due:
            send_campaign.delay(c.id)
        return {"dispatched": len(due)}
    finally:
        db.close()
