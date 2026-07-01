# app/schemas/reminder.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, time
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, time


class ReminderBase(BaseModel):
    medicine_id: int
    dosage: str
    frequency: str  # daily, weekly, as_needed
    times: List[str]  # ["08:00", "20:00"]
    days_of_week: Optional[List[int]] = None  # [1,3,5] - понедельник, среда, пятница
    start_date: datetime
    end_date: Optional[datetime] = None


class ReminderCreate(ReminderBase):
    pass


class ReminderResponse(ReminderBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class IntakeLogBase(BaseModel):
    reminder_id: int
    dosage_taken: str
    status: str = "taken"
    notes: Optional[str] = None


class IntakeLogCreate(IntakeLogBase):
    scheduled_time: datetime


class IntakeLogResponse(IntakeLogBase):
    id: int
    taken_at: datetime
    scheduled_time: datetime

    class Config:
        from_attributes = True


class ReminderBase(BaseModel):
    medicine_id: int
    dosage: str
    frequency: str  # daily, weekly, as_needed
    times: List[str]  # ["08:00", "20:00"]
    days_of_week: Optional[List[int]] = None
    start_date: datetime
    end_date: Optional[datetime] = None


class ReminderCreate(ReminderBase):
    pass


class ReminderResponse(ReminderBase):
    id: int
    medicine_name: Optional[str] = None  # Добавляем название лекарства
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True