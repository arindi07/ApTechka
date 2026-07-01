# app/api/v1/catalog.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.models.catalog import CatalogItem
from app.api.v1.auth import get_current_user
from app.models.user import User

router = APIRouter()


class CatalogItemSchema(BaseModel):
    id: int
    name: str
    category: str
    unit: str
    description: Optional[str] = None
    active_substance: Optional[str] = None
    manufacturer: Optional[str] = None

    class Config:
        from_attributes = True


@router.get("/", response_model=List[CatalogItemSchema])
def get_catalog(
        category: Optional[str] = None,
        search: Optional[str] = None,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить справочник лекарств"""
    query = db.query(CatalogItem)

    if category:
        query = query.filter(CatalogItem.category == category)

    if search:
        query = query.filter(
            (CatalogItem.name.ilike(f"%{search}%")) |
            (CatalogItem.active_substance.ilike(f"%{search}%"))
        )

    return query.order_by(CatalogItem.name).all()


@router.get("/categories")
def get_categories(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить все категории"""
    categories = db.query(CatalogItem.category).distinct().order_by(CatalogItem.category).all()
    return [c[0] for c in categories]