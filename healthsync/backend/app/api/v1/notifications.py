# app/api/v1/notifications.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.user import User
from app.models.medicine import Medicine
from app.models.reminder import Reminder
from app.api.v1.auth import get_current_user

router = APIRouter()


@router.get("/check")
def check_notifications(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Проверить уведомления (низкий запас, истекающие сроки, напоминания)"""

    today = datetime.now().date()
    notifications = []

    # 1. Проверяем низкий запас (осталось 3 или меньше)
    low_stock = db.query(Medicine).filter(
        Medicine.user_id == current_user.id,
        Medicine.quantity <= 3,
        Medicine.quantity > 0
    ).all()

    for med in low_stock:
        notifications.append({
            "type": "low_stock",
            "title": "Низкий запас!",
            "message": f"Лекарство '{med.name}' заканчивается. Осталось {med.quantity} {med.unit}",
            "medicine_id": med.id,
            "medicine_name": med.name
        })

    # 2. Проверяем просроченные
    expired = db.query(Medicine).filter(
        Medicine.user_id == current_user.id,
        Medicine.expiry_date < today
    ).all()

    for med in expired:
        notifications.append({
            "type": "expired",
            "title": "Просрочено!",
            "message": f"Лекарство '{med.name}' просрочено. Пора выбросить!",
            "medicine_id": med.id,
            "medicine_name": med.name
        })

    # 3. Проверяем истекающие в ближайшие 7 дней
    expiring_soon = db.query(Medicine).filter(
        Medicine.user_id == current_user.id,
        Medicine.expiry_date >= today,
        Medicine.expiry_date <= today + timedelta(days=7)
    ).all()

    for med in expiring_soon:
        days_left = (med.expiry_date - today).days
        notifications.append({
            "type": "expiring_soon",
            "title": "Скоро истекает!",
            "message": f"Лекарство '{med.name}' истекает через {days_left} дней. Дата: {med.expiry_date}",
            "medicine_id": med.id,
            "medicine_name": med.name
        })

    # 4. Проверяем напоминания на сегодня
    reminders = db.query(Reminder).filter(
        Reminder.user_id == current_user.id,
        Reminder.is_active == True,
        Reminder.start_date <= datetime.now(),
        (Reminder.end_date >= datetime.now()) | (Reminder.end_date == None)
    ).all()

    current_time = datetime.now().strftime("%H:%M")
    for rem in reminders:
        times = rem.times.split(",") if rem.times else []
        for t in times:
            if t == current_time or (
                    datetime.now().hour == int(t.split(':')[0]) and datetime.now().minute >= int(t.split(':')[1]) - 5):
                medicine = db.query(Medicine).filter(Medicine.id == rem.medicine_id).first()
                if medicine:
                    notifications.append({
                        "type": "reminder",
                        "title": "Время приема!",
                        "message": f"Пора принять {medicine.name} - {rem.dosage}",
                        "reminder_id": rem.id,
                        "medicine_name": medicine.name
                    })
                break

    return notifications