"""Tenant context: request-scoped isolation for multi-tenant operations.

Resolution order (first match wins):
1. JWT claim `tenant_id` (set at login when user belongs to a tenant)
2. `X-Tenant-ID` header (numeric id or slug)
3. `X-Tenant-Slug` header
4. Subdomain of `Host` header (e.g. acme.app.example.com → slug `acme`)

Platform admins (`role=admin` with no tenant) may operate cross-tenant when no
context is set. All other authenticated users must only access their tenant.
"""
from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass
from typing import Optional, Any

from fastapi import Request, HTTPException, status
from sqlalchemy.orm import Session

_tenant_id_ctx: ContextVar[Optional[int]] = ContextVar("tenant_id", default=None)
_tenant_slug_ctx: ContextVar[Optional[str]] = ContextVar("tenant_slug", default=None)


@dataclass(frozen=True)
class TenantContext:
    tenant_id: Optional[int]
    slug: Optional[str] = None
    source: str = "none"  # jwt | header | subdomain | none

    @property
    def is_set(self) -> bool:
        return self.tenant_id is not None


def set_tenant_context(tenant_id: Optional[int], slug: Optional[str] = None) -> None:
    _tenant_id_ctx.set(tenant_id)
    _tenant_slug_ctx.set(slug)


def clear_tenant_context() -> None:
    _tenant_id_ctx.set(None)
    _tenant_slug_ctx.set(None)


def get_current_tenant_id() -> Optional[int]:
    return _tenant_id_ctx.get()


def get_current_tenant_slug() -> Optional[str]:
    return _tenant_slug_ctx.get()


def get_tenant_context() -> TenantContext:
    tid = _tenant_id_ctx.get()
    slug = _tenant_slug_ctx.get()
    return TenantContext(tenant_id=tid, slug=slug, source="context" if tid else "none")


def extract_tenant_from_request(request: Request) -> tuple[Optional[str], str]:
    """Return (raw_value, source) without DB resolution."""
    header_id = request.headers.get("X-Tenant-ID")
    if header_id:
        return header_id.strip(), "header"

    header_slug = request.headers.get("X-Tenant-Slug")
    if header_slug:
        return header_slug.strip(), "header"

    host = request.headers.get("host", "")
    # strip port
    host = host.split(":")[0].lower()
    parts = host.split(".")
    # treat first label as slug when host has ≥3 labels and not localhost
    if len(parts) >= 3 and parts[0] not in ("www", "api", "app", "localhost"):
        return parts[0], "subdomain"

    return None, "none"


def resolve_tenant(db: Session, raw: str) -> Optional[Any]:
    """Resolve raw header/slug/id value to a Tenant row."""
    from app.models.tenant import Tenant

    if raw.isdigit():
        return db.query(Tenant).filter(Tenant.id == int(raw), Tenant.is_active == True).first()
    return db.query(Tenant).filter(Tenant.slug == raw, Tenant.is_active == True).first()


def require_tenant_id() -> int:
    tid = get_current_tenant_id()
    if tid is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant context required. Provide X-Tenant-ID header or login with a tenant-scoped account.",
        )
    return tid


def apply_tenant_filter(query, model, *, allow_null_for_admin: bool = False, is_admin: bool = False):
    """Filter a SQLAlchemy query by current tenant_id when the model has the column.

    Platform admins without tenant context see all rows when allow_null_for_admin=True.
    """
    if not hasattr(model, "tenant_id"):
        return query
    tid = get_current_tenant_id()
    if tid is not None:
        return query.filter(model.tenant_id == tid)
    if is_admin and allow_null_for_admin:
        return query
    # No tenant context for non-admin: return empty set rather than leak data
    return query.filter(False)
