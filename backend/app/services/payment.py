from typing import Optional
from app.core.config import settings
from app.models.order import Order
from app.models.user import User
from app.models.plan import Plan
from sqlalchemy.orm import Session

import stripe
from datetime import datetime, timedelta, timezone

def create_stripe_payment_intent(order: Order) -> Optional[dict]:
    if not settings.STRIPE_SECRET_KEY:
        return None
    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        intent = stripe.PaymentIntent.create(
            amount=int(order.amount * 100),
            currency=order.currency.lower(),
            metadata={"order_id": order.id, "user_id": order.user_id},
            description=f"Order #{order.id}",
        )
        order.payment_id = intent.id
        order.payment_method = "stripe"
        return {"client_secret": intent.client_secret, "intent_id": intent.id}
    except Exception as e:
        return None

def handle_stripe_webhook(payload: bytes, sig_header: str) -> Optional[dict]:
    if not settings.STRIPE_WEBHOOK_SECRET:
        return None
    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
        if event["type"] == "payment_intent.succeeded":
            intent = event["data"]["object"]
            return {"type": "payment_succeeded", "intent_id": intent["id"]}
        elif event["type"] == "payment_intent.payment_failed":
            intent = event["data"]["object"]
            return {"type": "payment_failed", "intent_id": intent["id"]}
        return {"type": event["type"]}
    except Exception as e:
        return None

def confirm_order_payment(db: Session, payment_id: str) -> Optional[Order]:
    order = db.query(Order).filter(Order.payment_id == payment_id).first()
    if order:
        order.status = "completed"
        if order.plan_id:
            user = db.query(User).filter(User.id == order.user_id).first()
            if user:
                user.plan_id = order.plan_id
                plan = db.query(Plan).filter(Plan.id == order.plan_id).first()
                if plan:
                    user.plan_expiry = datetime.now(timezone.utc) + timedelta(days=plan.duration_days)
        db.commit()
        db.refresh(order)
    return order
