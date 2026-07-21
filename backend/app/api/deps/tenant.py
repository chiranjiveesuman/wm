"""FastAPI dependencies for tenant-aware endpoints."""
from __future__ import annotations

from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.tenant import (
    get_current_tenant_id,
    require_tenant_id,
    set_tenant_context,
    resolve_tenant,
    extract_tenant_from_request,
)
from app.models.user import User
from app.models.tenant import Tenant


async def get_optional_tenant(
    request: Request,
    db: Session = Depends(get_db),
) -> Optional[Tenant]:
    """Resolve tenant from request headers/subdomain if present."""
    tid = get_current_tenant_id()
    if tid is not None:
        return db.query(Tenant).filter(Tenant.id == tid).first()

    raw, _source = extract_tenant_from_request(request)
    if not raw:
        return None
    tenant = resolve_tenant(db, raw)
    if tenant:
        set_tenant_context(tenant.id, tenant.slug)
    return tenant


async def get_required_tenant(
    tenant: Optional[Tenant] = Depends(get_optional_tenant),
) -> Tenant:
    if tenant is None:
        require_tenant_id()  # raises 400
        raise HTTPException(status_code=400, detail="Tenant not found")
    return tenant


async def enforce_user_tenant(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    """Ensure authenticated user's tenant matches request tenant context.

    Platform admins may cross tenants. Other users are pinned to their tenant_id.
    """
    if current_user.role == "admin" and current_user.tenant_id is None:
        return current_user

    user_tid = current_user.tenant_id
    ctx_tid = get_current_tenant_id()

    if user_tid is not None:
        if ctx_tid is None:
            # Bind context from the user record
            tenant = db.query(Tenant).filter(Tenant.id == user_tid).first()
            set_tenant_context(user_tid, tenant.slug if tenant else None)
        elif ctx_tid != user_tid:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Tenant mismatch: you cannot access another organization",
            )
    return current_user
