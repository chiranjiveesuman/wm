from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.user import User
from app.models.order import Order
from app.models.plan import Plan
from app.schemas.schemas import PlanResponse
from typing import List

router = APIRouter(prefix="/api/payments", tags=["Payments"])

@router.post("/stripe/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    from app.services.payment import handle_stripe_webhook, confirm_order_payment
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")
    result = handle_stripe_webhook(payload, sig_header)
    if not result:
        raise HTTPException(400, "Webhook signature verification failed")
    if result.get("type") == "payment_succeeded":
        confirm_order_payment(db, result["intent_id"])
    return {"received": True}

@router.get("/plans", response_model=List[PlanResponse])
def list_public_plans(db: Session = Depends(get_db)):
    return db.query(Plan).filter(Plan.is_active == True).all()

@router.post("/create-order")
def create_order(plan_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    plan = db.query(Plan).filter(Plan.id == plan_id, Plan.is_active == True).first()
    if not plan:
        raise HTTPException(404, "Plan not found")
    order = Order(
        user_id=current_user.id,
        plan_id=plan.id,
        amount=plan.price,
        currency="USD",
        status="pending",
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return {
        "order_id": order.id,
        "amount": order.amount,
        "currency": order.currency,
        "status": order.status,
    }
