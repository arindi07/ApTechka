# app/models/reminder.py
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Time, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Reminder(Base):
    """Модель напоминания о приеме лекарства"""

    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Информация о приеме
    dosage = Column(String(50), nullable=False)  # дозировка: "1 таблетка", "2 мл"
    frequency = Column(String(20), nullable=False)  # daily, weekly, as_needed
    times = Column(String(200), nullable=False)  # время приема через запятую: "08:00,20:00"
    days_of_week = Column(String(50), nullable=True)  # дни недели: "1,3,5"

    # Период действия
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=True)

    # Статус
    is_active = Column(Boolean, default=True)
    last_notified = Column(DateTime, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связи
    medicine = relationship("Medicine", backref="reminders")
    user = relationship("User", backref="reminders")


class IntakeLog(Base):
    """Модель истории приема"""

    __tablename__ = "intake_logs"

    id = Column(Integer, primary_key=True, index=True)
    reminder_id = Column(Integer, ForeignKey("reminders.id"), nullable=True)  # nullable=True
    medicine_id = Column(Integer, ForeignKey("medicines.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    taken_at = Column(DateTime, server_default=func.now())
    scheduled_time = Column(DateTime, nullable=False)
    dosage_taken = Column(String(50), nullable=False)
    status = Column(String(20), default="taken")
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())