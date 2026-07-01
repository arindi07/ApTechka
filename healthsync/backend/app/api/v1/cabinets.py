# app/api/v1/cabinets.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.cabinet import Cabinet
from app.models.medicine import Medicine
from app.models.user import User
from app.schemas.cabinet import CabinetCreate, CabinetUpdate, CabinetResponse
from app.api.v1.auth import get_current_user

router = APIRouter()


@router.post("/", response_model=CabinetResponse)
def create_cabinet(
        cabinet: CabinetCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Создать новую аптечку"""

    db_cabinet = Cabinet(
        user_id=current_user.id,
        name=cabinet.name,
        description=cabinet.description,
        icon=cabinet.icon,
        color=cabinet.color,
        is_default=cabinet.is_default
    )

    db.add(db_cabinet)
    db.commit()
    db.refresh(db_cabinet)

    return db_cabinet


@router.get("/", response_model=List[CabinetResponse])
def get_cabinets(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить все аптечки пользователя"""
    cabinets = db.query(Cabinet).filter(Cabinet.user_id == current_user.id).all()
    return cabinets


@router.get("/{cabinet_id}", response_model=CabinetResponse)
def get_cabinet(
        cabinet_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Получить аптечку по ID"""
    cabinet = db.query(Cabinet).filter(
        Cabinet.id == cabinet_id,
        Cabinet.user_id == current_user.id
    ).first()

    if not cabinet:
        raise HTTPException(status_code=404, detail="Аптечка не найдена")

    return cabinet


@router.put("/{cabinet_id}", response_model=CabinetResponse)
def update_cabinet(
        cabinet_id: int,
        cabinet_update: CabinetUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Обновить аптечку"""
    cabinet = db.query(Cabinet).filter(
        Cabinet.id == cabinet_id,
        Cabinet.user_id == current_user.id
    ).first()

    if not cabinet:
        raise HTTPException(status_code=404, detail="Аптечка не найдена")

    for key, value in cabinet_update.dict(exclude_unset=True).items():
        setattr(cabinet, key, value)

    db.commit()
    db.refresh(cabinet)

    return cabinet


@router.delete("/{cabinet_id}")
def delete_cabinet(
        cabinet_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Удалить аптечку"""
    cabinet = db.query(Cabinet).filter(
        Cabinet.id == cabinet_id,
        Cabinet.user_id == current_user.id
    ).first()

    if not cabinet:
        raise HTTPException(status_code=404, detail="Аптечка не найдена")

    # Переносим лекарства в основную аптечку или удаляем
    default_cabinet = db.query(Cabinet).filter(
        Cabinet.user_id == current_user.id,
        Cabinet.is_default == True
    ).first()

    if default_cabinet:
        # Переносим лекарства в основную аптечку
        medicines = db.query(Medicine).filter(Medicine.cabinet_id == cabinet_id).all()
        for med in medicines:
            med.cabinet_id = default_cabinet.id
    else:
        # Если нет основной, удаляем лекарства
        db.query(Medicine).filter(Medicine.cabinet_id == cabinet_id).delete()

    db.delete(cabinet)
    db.commit()

    return {"message": "Аптечка удалена"}


@router.post("/default/{cabinet_id}")
def set_default_cabinet(
        cabinet_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """Установить аптечку как основную"""

    # Снимаем флаг со всех аптечек
    db.query(Cabinet).filter(Cabinet.user_id == current_user.id).update({Cabinet.is_default: False})

    # Устанавливаем выбранную
    cabinet = db.query(Cabinet).filter(
        Cabinet.id == cabinet_id,
        Cabinet.user_id == current_user.id
    ).first()

    if not cabinet:
        raise HTTPException(status_code=404, detail="Аптечка не найдена")

    cabinet.is_default = True
    db.commit()

    return {"message": "Основная аптечка установлена"}