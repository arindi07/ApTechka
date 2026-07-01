# app/schemas/medicine.py
from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime


class MedicineBase(BaseModel):
    name: str
    category: Optional[str] = None
    description: Optional[str] = None
    active_substance: Optional[str] = None
    manufacturer: Optional[str] = None
    quantity: float = 0
    unit: str = "шт"
    expiry_date: Optional[date] = None
    cabinet_id: Optional[int] = None


class MedicineCreate(MedicineBase):
    pass


class MedicineUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None  # <-- ДОБАВЬТЕ ЭТУ СТРОКУ
    description: Optional[str] = None
    active_substance: Optional[str] = None
    manufacturer: Optional[str] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    expiry_date: Optional[date] = None
    cabinet_id: Optional[int] = None


class MedicineResponse(MedicineBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True