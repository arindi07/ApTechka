# app/api/v1/stats.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from typing import List, Dict
from app.core.database import get_db
from app.models.user import User
from app.models.medicine import Medicine
from app.models.reminder import IntakeLog
from app.api.v1.auth import get_current_user
from app.models.cabinet import Cabinet

router = APIRouter()


@router.get("/dashboard")
def get_dashboard_stats(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить статистику для дашборда"""

    try:
        today = datetime.now().date()

        # Общая статистика по всем лекарствам пользователя
        total_medicines_all = db.query(Medicine).filter(
            Medicine.user_id == current_user.id
        ).count()

        # Просроченные все
        expired_all = db.query(Medicine).filter(
            Medicine.user_id == current_user.id,
            Medicine.expiry_date < today
        ).count()

        # Истекающие все
        expiring_all = db.query(Medicine).filter(
            Medicine.user_id == current_user.id,
            Medicine.expiry_date >= today,
            Medicine.expiry_date <= today + timedelta(days=30)
        ).count()

        # Статистика приема за последние 7 дней (все приемы)
        seven_days_ago = datetime.now() - timedelta(days=7)
        weekly_intake_raw = db.query(
            func.date(IntakeLog.taken_at).label('date'),
            func.count(IntakeLog.id).label('count')
        ).filter(
            IntakeLog.user_id == current_user.id,
            IntakeLog.taken_at >= seven_days_ago
        ).group_by(func.date(IntakeLog.taken_at)).all()

        weekly_intake = [{"date": str(d[0]), "count": d[1]} for d in weekly_intake_raw]

        # Статистика приемов по напоминаниям за неделю
        weekly_reminder_intake = db.query(
            func.date(IntakeLog.taken_at).label('date'),
            func.count(IntakeLog.id).label('count')
        ).filter(
            IntakeLog.user_id == current_user.id,
            IntakeLog.taken_at >= seven_days_ago,
            IntakeLog.reminder_id.isnot(None)
        ).group_by(func.date(IntakeLog.taken_at)).all()

        weekly_reminders = [{"date": str(d[0]), "count": d[1]} for d in weekly_reminder_intake]

        # Популярные лекарства
        popular_raw = db.query(
            Medicine.name,
            func.count(IntakeLog.id).label('taken_count')
        ).join(IntakeLog, Medicine.id == IntakeLog.medicine_id).filter(
            IntakeLog.user_id == current_user.id
        ).group_by(Medicine.name).order_by(func.count(IntakeLog.id).desc()).limit(5).all()

        popular = [{"name": p[0], "taken": p[1]} for p in popular_raw]

        return {
            "total_medicines_all": total_medicines_all,
            "expired_all": expired_all,
            "expiring_all": expiring_all,
            "weekly_intake": weekly_intake,
            "weekly_reminders": weekly_reminders,
            "popular": popular
        }

    except Exception as e:
        print(f"Ошибка статистики: {e}")
        return {
            "total_medicines_all": 0,
            "expired_all": 0,
            "expiring_all": 0,
            "weekly_intake": [],
            "weekly_reminders": [],
            "popular": []
        }


@router.get("/cabinet/{cabinet_id}")
def get_cabinet_stats(
        cabinet_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить статистику для конкретной аптечки"""

    try:
        today = datetime.now().date()

        # Проверяем, что аптечка принадлежит пользователю
        cabinet = db.query(Cabinet).filter(
            Cabinet.id == cabinet_id,
            Cabinet.user_id == current_user.id
        ).first()

        if not cabinet:
            raise HTTPException(status_code=404, detail="Аптечка не найдена")

        # Лекарства в этой аптечке
        medicines = db.query(Medicine).filter(
            Medicine.user_id == current_user.id,
            Medicine.cabinet_id == cabinet_id
        ).all()

        total = len(medicines)
        expired = len([m for m in medicines if m.expiry_date and m.expiry_date < today])
        expiring_soon = len([m for m in medicines if
                             m.expiry_date and m.expiry_date >= today and m.expiry_date <= today + timedelta(days=30)])

        return {
            "cabinet_id": cabinet_id,
            "cabinet_name": cabinet.name,
            "total": total,
            "expired": expired,
            "expiring_soon": expiring_soon
        }

    except Exception as e:
        print(f"Ошибка: {e}")
        return {
            "total": 0,
            "expired": 0,
            "expiring_soon": 0
        }