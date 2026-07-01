# app/schemas/cabinet.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class CabinetBase(BaseModel):
    name: str
    description: Optional[str] = None
    icon: str = "🏠"
    color: str = "#2196F3"
    is_default: bool = False


class CabinetCreate(CabinetBase):
    pass


class CabinetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    is_default: Optional[bool] = None


class CabinetResponse(CabinetBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True