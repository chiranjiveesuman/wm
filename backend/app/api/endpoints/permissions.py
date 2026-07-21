from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.permission import Permission, PermissionGroup, RolePermission
from app.schemas.schemas import (
    PermissionCreate, PermissionResponse,
    PermissionGroupCreate, PermissionGroupResponse,
    RolePermissionCreate,
)

router = APIRouter(prefix="/api/permissions", tags=["Permissions"], dependencies=[Depends(require_role("admin"))])


# ── Permission Groups ────────────────────────────────────────────────────────

@router.get("/groups")
def list_groups(db: Session = Depends(get_db)):
    groups = db.query(PermissionGroup).order_by(PermissionGroup.sort_order).all()
    return {"items": [PermissionGroupResponse.model_validate(g) for g in groups]}


@router.post("/groups", response_model=PermissionGroupResponse)
def create_group(data: PermissionGroupCreate, db: Session = Depends(get_db)):
    group = PermissionGroup(**data.model_dump())
    db.add(group)
    db.commit()
    db.refresh(group)
    return group


@router.put("/groups/{group_id}", response_model=PermissionGroupResponse)
def update_group(group_id: int, data: PermissionGroupCreate, db: Session = Depends(get_db)):
    group = db.query(PermissionGroup).filter(PermissionGroup.id == group_id).first()
    if not group:
        raise HTTPException(404, "Group not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(group, key, value)
    db.commit()
    db.refresh(group)
    return group


@router.delete("/groups/{group_id}")
def delete_group(group_id: int, db: Session = Depends(get_db)):
    group = db.query(PermissionGroup).filter(PermissionGroup.id == group_id).first()
    if not group:
        raise HTTPException(404, "Group not found")
    db.delete(group)
    db.commit()
    return {"message": "Group deleted"}


# ── Permissions ──────────────────────────────────────────────────────────────

@router.get("/")
def list_permissions(group_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(Permission)
    if group_id is not None:
        query = query.filter(Permission.group_id == group_id)
    permissions = query.order_by(Permission.codename).all()
    return {"items": [PermissionResponse.model_validate(p) for p in permissions]}


@router.post("/", response_model=PermissionResponse)
def create_permission(data: PermissionCreate, db: Session = Depends(get_db)):
    existing = db.query(Permission).filter(Permission.codename == data.codename).first()
    if existing:
        raise HTTPException(400, "Permission with this codename already exists")
    perm = Permission(**data.model_dump())
    db.add(perm)
    db.commit()
    db.refresh(perm)
    return perm


@router.delete("/{permission_id}")
def delete_permission(permission_id: int, db: Session = Depends(get_db)):
    perm = db.query(Permission).filter(Permission.id == permission_id).first()
    if not perm:
        raise HTTPException(404, "Permission not found")
    db.delete(perm)
    db.commit()
    return {"message": "Permission deleted"}


# ── Role ↔ Permission Mappings ──────────────────────────────────────────────

@router.get("/roles")
def list_role_permissions(db: Session = Depends(get_db)):
    mappings = db.query(RolePermission).all()
    roles = {}
    for m in mappings:
        roles.setdefault(m.role, []).append(m.permission_codename)
    return roles


@router.post("/roles")
def assign_permission_to_role(data: RolePermissionCreate, db: Session = Depends(get_db)):
    existing = db.query(RolePermission).filter(
        RolePermission.role == data.role,
        RolePermission.permission_codename == data.permission_codename,
    ).first()
    if existing:
        return {"message": "Permission already assigned to this role"}
    mapping = RolePermission(**data.model_dump())
    db.add(mapping)
    db.commit()
    return {"message": "Permission assigned to role"}


@router.delete("/roles/{role}/{codename}")
def remove_permission_from_role(role: str, codename: str, db: Session = Depends(get_db)):
    mapping = db.query(RolePermission).filter(
        RolePermission.role == role,
        RolePermission.permission_codename == codename,
    ).first()
    if not mapping:
        raise HTTPException(404, "Mapping not found")
    db.delete(mapping)
    db.commit()
    return {"message": "Permission removed from role"}
