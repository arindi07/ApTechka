from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Text, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Medicine(Base):
    __tablename__ = "medicines"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    cabinet_id = Column(Integer, ForeignKey("cabinets.id"), nullable=True)
    name = Column(String(200), nullable=False)
    category = Column(String(100), nullable=True)  # <-- ДОБАВЬТЕ ЭТУ СТРОКУ
    description = Column(Text, nullable=True)
    active_substance = Column(String(200), nullable=True)
    manufacturer = Column(String(200), nullable=True)
    quantity = Column(Float, default=0)
    unit = Column(String(20), default="шт")
    expiry_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    user = relationship("User", back_populates="medicines")
    cabinet = relationship("Cabinet", back_populates="medicines")