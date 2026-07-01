# app/api/v1/reminders.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
import json

from app.core.database import get_db
from app.models.reminder import Reminder, IntakeLog
from app.models.medicine import Medicine
from app.models.user import User
from app.schemas.reminder import ReminderCreate, ReminderResponse, IntakeLogCreate, IntakeLogResponse
from app.api.v1.auth import get_current_user

router = APIRouter()


@router.post("/", response_model=ReminderResponse)
def create_reminder(
        reminder: ReminderCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Создать напоминание о приеме лекарства"""

    print(f"Создание напоминания: {reminder}")

    # Проверяем, что лекарство принадлежит пользователю
    medicine = db.query(Medicine).filter(
        Medicine.id == reminder.medicine_id,
        Medicine.user_id == current_user.id
    ).first()

    if not medicine:
        print(f"Лекарство {reminder.medicine_id} не найдено")
        raise HTTPException(status_code=404, detail="Лекарство не найдено")

    # Преобразуем times из списка в строку
    times_str = ",".join(reminder.times)
    days_str = ",".join(map(str, reminder.days_of_week)) if reminder.days_of_week else None

    db_reminder = Reminder(
        medicine_id=reminder.medicine_id,
        user_id=current_user.id,
        dosage=reminder.dosage,
        frequency=reminder.frequency,
        times=times_str,
        days_of_week=days_str,
        start_date=reminder.start_date,
        end_date=reminder.end_date
    )

    db.add(db_reminder)
    db.commit()
    db.refresh(db_reminder)

    print(f"Напоминание создано: id={db_reminder.id}")

    # Возвращаем объект с правильным форматом times
    return {
        "id": db_reminder.id,
        "medicine_id": db_reminder.medicine_id,
        "medicine_name": medicine.name,
        "dosage": db_reminder.dosage,
        "frequency": db_reminder.frequency,
        "times": db_reminder.times.split(",") if db_reminder.times else [],
        "days_of_week": [int(d) for d in db_reminder.days_of_week.split(",")] if db_reminder.days_of_week else None,
        "start_date": db_reminder.start_date,
        "end_date": db_reminder.end_date,
        "is_active": db_reminder.is_active,
        "created_at": db_reminder.created_at
    }


@router.get("/", response_model=List[ReminderResponse])
def get_reminders(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить все напоминания пользователя с названиями лекарств"""
    reminders = db.query(Reminder).filter(
        Reminder.user_id == current_user.id,
        Reminder.is_active == True
    ).all()

    # Преобразуем times обратно в список для ответа
    result = []
    for r in reminders:
        # Получаем название лекарства
        medicine = db.query(Medicine).filter(Medicine.id == r.medicine_id).first()
        medicine_name = medicine.name if medicine else "Неизвестно"

        r_dict = {
            "id": r.id,
            "medicine_id": r.medicine_id,
            "medicine_name": medicine_name,  # Добавляем название лекарства
            "dosage": r.dosage,
            "frequency": r.frequency,
            "times": r.times.split(",") if r.times else [],
            "days_of_week": [int(d) for d in r.days_of_week.split(",")] if r.days_of_week else None,
            "start_date": r.start_date,
            "end_date": r.end_date,
            "is_active": r.is_active,
            "created_at": r.created_at
        }
        result.append(ReminderResponse(**r_dict))

    return result


@router.post("/intake", response_model=IntakeLogResponse)
def log_intake(
        intake: IntakeLogCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Отметить прием лекарства"""

    reminder = db.query(Reminder).filter(
        Reminder.id == intake.reminder_id,
        Reminder.user_id == current_user.id
    ).first()

    if not reminder:
        raise HTTPException(status_code=404, detail="Напоминание не найдено")

    db_intake = IntakeLog(
        reminder_id=intake.reminder_id,
        medicine_id=reminder.medicine_id,
        user_id=current_user.id,
        dosage_taken=intake.dosage_taken,
        status=intake.status,
        scheduled_time=intake.scheduled_time,
        notes=intake.notes
    )

    db.add(db_intake)
    db.commit()
    db.refresh(db_intake)

    return db_intake


@router.get("/intake/history")
def get_intake_history(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить историю приемов"""

    history = db.query(IntakeLog).filter(
        IntakeLog.user_id == current_user.id
    ).order_by(IntakeLog.taken_at.desc()).limit(50).all()

    return [
        {
            "id": h.id,
            "medicine_id": h.medicine_id,
            "dosage": h.dosage_taken,
            "taken_at": h.taken_at,
            "status": h.status
        } for h in history
    ]


@router.delete("/{reminder_id}")
def delete_reminder(
        reminder_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Удалить напоминание и все связанные записи приема"""

    reminder = db.query(Reminder).filter(
        Reminder.id == reminder_id,
        Reminder.user_id == current_user.id
    ).first()

    if not reminder:
        raise HTTPException(status_code=404, detail="Напоминание не найдено")

    # Сначала удаляем все записи приема (intake_logs) связанные с этим напоминанием
    db.query(IntakeLog).filter(IntakeLog.reminder_id == reminder_id).delete()

    # Теперь удаляем само напоминание
    db.delete(reminder)
    db.commit()

    return {"message": "Напоминание удалено"}