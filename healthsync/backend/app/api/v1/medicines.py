# app/api/v1/medicines.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime  # ДОБАВЬТЕ ЭТУ СТРОКУ

from app.core.database import get_db
from app.models.medicine import Medicine
from app.models.user import User
from app.models.reminder import IntakeLog  # ДОБАВЬТЕ ЭТУ СТРОКУ
from app.schemas.medicine import MedicineCreate, MedicineUpdate, MedicineResponse
from app.api.v1.auth import get_current_user

router = APIRouter()


@router.get("/", response_model=List[MedicineResponse])
def get_medicines(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить все лекарства пользователя"""
    medicines = db.query(Medicine).filter(Medicine.user_id == current_user.id).all()
    return medicines


@router.post("/", response_model=MedicineResponse)
def create_medicine(
        medicine: MedicineCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Добавить новое лекарство"""
    db_medicine = Medicine(
        **medicine.dict(),
        user_id=current_user.id
    )
    db.add(db_medicine)
    db.commit()
    db.refresh(db_medicine)
    return db_medicine


@router.get("/{medicine_id}", response_model=MedicineResponse)
def get_medicine(
        medicine_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить конкретное лекарство"""
    medicine = db.query(Medicine).filter(
        Medicine.id == medicine_id,
        Medicine.user_id == current_user.id
    ).first()

    if not medicine:
        raise HTTPException(status_code=404, detail="Лекарство не найдено")

    return medicine


@router.put("/{medicine_id}", response_model=MedicineResponse)
def update_medicine(
        medicine_id: int,
        medicine_update: MedicineUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Обновить лекарство"""
    medicine = db.query(Medicine).filter(
        Medicine.id == medicine_id,
        Medicine.user_id == current_user.id
    ).first()

    if not medicine:
        raise HTTPException(status_code=404, detail="Лекарство не найдено")

    for key, value in medicine_update.dict(exclude_unset=True).items():
        setattr(medicine, key, value)

    db.commit()
    db.refresh(medicine)
    return medicine


@router.post("/{medicine_id}/take")
def take_medicine(
        medicine_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Отметить прием лекарства (уменьшить количество и добавить в историю)"""

    medicine = db.query(Medicine).filter(
        Medicine.id == medicine_id,
        Medicine.user_id == current_user.id
    ).first()

    if not medicine:
        raise HTTPException(status_code=404, detail="Лекарство не найдено")

    if medicine.quantity <= 0:
        raise HTTPException(status_code=400, detail="Лекарство закончилось")

    # Уменьшаем количество
    medicine.quantity -= 1
    db.commit()
    db.refresh(medicine)

    # Добавляем запись в историю приема
    intake_log = IntakeLog(
        reminder_id=None,  # Это не из напоминания, а просто прием
        medicine_id=medicine.id,
        user_id=current_user.id,
        dosage_taken="1 доза",
        status="taken",
        scheduled_time=datetime.now(),
        notes="Ручной прием"
    )
    db.add(intake_log)
    db.commit()

    # Проверяем низкий запас
    if medicine.quantity <= 3 and medicine.quantity > 0:
        return {
            "message": f"Прием отмечен! Осталось {medicine.quantity} {medicine.unit}",
            "warning": f"Внимание! Осталось всего {medicine.quantity} {medicine.unit}",
            "quantity": medicine.quantity
        }
    elif medicine.quantity == 0:
        return {
            "message": "Прием отмечен! Лекарство закончилось",
            "warning": "Лекарство закончилось! Пора пополнить аптечку",
            "quantity": medicine.quantity
        }
    else:
        return {
            "message": f"Прием отмечен! Осталось {medicine.quantity} {medicine.unit}",
            "quantity": medicine.quantity
        }


@router.delete("/{medicine_id}")
def delete_medicine(
        medicine_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Удалить лекарство"""
    medicine = db.query(Medicine).filter(
        Medicine.id == medicine_id,
        Medicine.user_id == current_user.id
    ).first()

    if not medicine:
        raise HTTPException(status_code=404, detail="Лекарство не найдено")

    db.delete(medicine)
    db.commit()

    return {"message": "Лекарство удалено"}
