from fastapi import HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Type, TypeVar, Optional

ModelType = TypeVar("ModelType")


def generic_update(
    db: Session,
    model_cls: Type[ModelType],
    record_id: int,
    update_data: BaseModel,
    owner_filter=None,
) -> ModelType:
    query = db.query(model_cls).filter(model_cls.id == record_id)
    if owner_filter is not None:
        query = query.filter(owner_filter)
    obj = query.first()
    if not obj:
        raise HTTPException(404, f"{model_cls.__name__} not found")
    for key, value in update_data.model_dump(exclude_unset=True).items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


def generic_toggle_active(
    db: Session,
    model_cls: Type[ModelType],
    record_id: int,
    owner_filter=None,
) -> ModelType:
    query = db.query(model_cls).filter(model_cls.id == record_id)
    if owner_filter is not None:
        query = query.filter(owner_filter)
    obj = query.first()
    if not obj:
        raise HTTPException(404, f"{model_cls.__name__} not found")
    obj.is_active = not obj.is_active
    db.commit()
    return obj
