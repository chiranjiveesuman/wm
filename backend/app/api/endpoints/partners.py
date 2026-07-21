from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.core.security import get_current_user, require_role, create_access_token
from app.models.partner import Partner
from app.schemas.schemas import PartnerCreate, PartnerResponse

router = APIRouter(prefix="/api/partners", tags=["Partners"], dependencies=[Depends(require_role("admin"))])


@router.get("/")
def list_partners(
    search: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    query = db.query(Partner)
    if search:
        query = query.filter(
            Partner.name.ilike(f"%{search}%") | Partner.company.ilike(f"%{search}%") | Partner.email.ilike(f"%{search}%")
        )
    total = query.count()
    partners = query.order_by(Partner.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {
        "items": [PartnerResponse.model_validate(p) for p in partners],
        "total": total,
        "page": page,
        "limit": limit,
    }


@router.post("/", response_model=PartnerResponse)
def create_partner(data: PartnerCreate, db: Session = Depends(get_db)):
    existing = db.query(Partner).filter(Partner.email == data.email).first()
    if existing:
        raise HTTPException(400, "Partner with this email already exists")
    partner = Partner(**data.model_dump())
    partner.api_key = create_access_token({"sub": data.email, "type": "partner_api"})
    db.add(partner)
    db.commit()
    db.refresh(partner)
    return partner


@router.get("/{partner_id}", response_model=PartnerResponse)
def get_partner(partner_id: int, db: Session = Depends(get_db)):
    partner = db.query(Partner).filter(Partner.id == partner_id).first()
    if not partner:
        raise HTTPException(404, "Partner not found")
    return partner


@router.put("/{partner_id}", response_model=PartnerResponse)
def update_partner(partner_id: int, data: PartnerCreate, db: Session = Depends(get_db)):
    partner = db.query(Partner).filter(Partner.id == partner_id).first()
    if not partner:
        raise HTTPException(404, "Partner not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(partner, key, value)
    db.commit()
    db.refresh(partner)
    return partner


@router.delete("/{partner_id}")
def delete_partner(partner_id: int, db: Session = Depends(get_db)):
    partner = db.query(Partner).filter(Partner.id == partner_id).first()
    if not partner:
        raise HTTPException(404, "Partner not found")
    db.delete(partner)
    db.commit()
    return {"message": "Partner deleted"}
