# backend/app/api/v1/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
import random

from app.core.database import get_db
from app.core.security import get_password_hash, verify_password, create_access_token, verify_token
from app.models.user import User
from app.models.reset_code import ResetCode
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

router = APIRouter()


@router.post("/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # ... (оставляем как есть)
    pass


@router.post("/login")  # <-- Убрали response_model=Token
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """
    Вход пользователя
    """
    print(f"Попытка входа: {login_data.phone}")

    user = db.query(User).filter(User.phone == login_data.phone).first()

    if not user:
        print(f"Пользователь не найден: {login_data.phone}")
        raise HTTPException(status_code=400, detail="Неверный телефон или пароль")

    print(f"Пользователь найден: {user.full_name}")

    if not verify_password(login_data.password, user.hashed_password):
        print("Пароль не совпадает")
        raise HTTPException(status_code=400, detail="Неверный телефон или пароль")

    print("Пароль верный, создаем токен")

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "phone": user.phone,
            "email": user.email,
            "full_name": user.full_name,
            "is_active": user.is_active,
            "created_at": user.created_at
        }
    }

@router.post("/check-user")
def check_user(request: dict, db: Session = Depends(get_db)):
    """Проверяет, существует ли пользователь с таким телефоном"""
    phone = request.get("phone")
    if not phone:
        raise HTTPException(status_code=400, detail="Телефон не указан")

    user = db.query(User).filter(User.phone == phone).first()
    return {"exists": user is not None}


@router.post("/send-reset-code")
def send_reset_code(request: dict, db: Session = Depends(get_db)):
    """Отправляет код подтверждения на телефон"""
    phone = request.get("phone")
    if not phone:
        raise HTTPException(status_code=400, detail="Телефон не указан")

    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    # Удаляем старые неиспользованные коды
    db.query(ResetCode).filter(
        ResetCode.user_id == user.id,
        ResetCode.is_used == 0
    ).delete()

    # Генерируем 6-значный код
    code = str(random.randint(100000, 999999))

    # Сохраняем в БД
    reset_code = ResetCode(
        user_id=user.id,
        code=code,
        expires_at=datetime.now() + timedelta(minutes=10)
    )
    db.add(reset_code)
    db.commit()

    print(f"🔑 Код для {phone}: {code}")

    return {"message": "Код отправлен"}


@router.post("/reset-password")
def reset_password(request: dict, db: Session = Depends(get_db)):
    """Сброс пароля по коду"""
    phone = request.get("phone")
    code = request.get("code")
    new_password = request.get("new_password")

    if not phone or not code or not new_password:
        raise HTTPException(status_code=400, detail="Все поля обязательны")

    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    reset_code = db.query(ResetCode).filter(
        ResetCode.user_id == user.id,
        ResetCode.code == code,
        ResetCode.is_used == 0,
        ResetCode.expires_at > datetime.now()
    ).first()

    if not reset_code:
        raise HTTPException(status_code=400, detail="Неверный или истёкший код")

    reset_code.is_used = 1
    user.hashed_password = get_password_hash(new_password)
    db.commit()

    return {"message": "Пароль успешно изменён"}


@router.get("/users", response_model=List[UserResponse])
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users


@router.get("/me", response_model=UserResponse)
def get_current_user(token: str, db: Session = Depends(get_db)):
    payload = verify_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Невалидный токен")
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


def get_current_user_dependency(
        token: str = Depends(oauth2_scheme),
        db: Session = Depends(get_db)
):
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный токен"
        )
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    return user

# Алиас для обратной совместимости
get_current_user = get_current_user_dependency