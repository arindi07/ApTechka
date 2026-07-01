# app/models/catalog.py
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.core.database import Base


class CatalogItem(Base):
    __tablename__ = "catalog"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, unique=True)
    category = Column(String(100), nullable=False)
    unit = Column(String(20), default="шт")
    description = Column(Text, nullable=True)
    active_substance = Column(String(200), nullable=True)
    manufacturer = Column(String(200), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())