from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.core.tenant import apply_tenant_filter, get_current_tenant_id
from app.models.user import User
from app.models.tenant import Tenant
from app.schemas.schemas import TenantCreate, TenantResponse

router = APIRouter(prefix="/api/tenants", tags=["Tenants"], dependencies=[Depends(require_role("admin"))])


@router.get("/")
def list_tenants(
    search: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    query = db.query(Tenant)
    if search:
        query = query.filter(Tenant.name.ilike(f"%{search}%") | Tenant.slug.ilike(f"%{search}%"))
    total = query.count()
    tenants = query.order_by(Tenant.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    return {
        "items": [TenantResponse.model_validate(t) for t in tenants],
        "total": total,
        "page": page,
        "limit": limit,
    }


@router.post("/", response_model=TenantResponse)
def create_tenant(data: TenantCreate, db: Session = Depends(get_db)):
    existing = db.query(Tenant).filter(
        (Tenant.slug == data.slug) | (Tenant.domain == data.domain)
    ).first()
    if existing:
        raise HTTPException(400, "Tenant with this slug or domain already exists")
    tenant = Tenant(**data.model_dump())
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant


@router.get("/{tenant_id}", response_model=TenantResponse)
def get_tenant(tenant_id: int, db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(404, "Tenant not found")
    return tenant


@router.put("/{tenant_id}", response_model=TenantResponse)
def update_tenant(tenant_id: int, data: TenantCreate, db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(404, "Tenant not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(tenant, key, value)
    db.commit()
    db.refresh(tenant)
    return tenant


@router.delete("/{tenant_id}")
def delete_tenant(tenant_id: int, db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(404, "Tenant not found")
    db.delete(tenant)
    db.commit()
    return {"message": "Tenant deleted"}


@router.get("/{tenant_id}/users")
def list_tenant_users(tenant_id: int, db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(404, "Tenant not found")
    users = db.query(User).filter(User.tenant_id == tenant_id).order_by(User.created_at.desc()).all()
    return {"items": [{"id": u.id, "name": u.name, "email": u.email, "role": u.role} for u in users]}
