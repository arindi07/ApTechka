# backend/app/schemas/user.py
from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import datetime


# Базовые схемы
class UserBase(BaseModel):
    """Базовая схема пользователя"""
    phone: str
    email: Optional[EmailStr] = None
    full_name: str


# Схема для создания пользователя (регистрации)
class UserCreate(UserBase):
    """Схема для регистрации"""
    password: str

    # Убираем валидацию для теста
    # @validator('phone')
    # def validate_phone(cls, v):
    #     return v

    @validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Пароль должен быть минимум 6 символов')
        return v


# Схема для входа
class UserLogin(BaseModel):
    """Схема для входа"""
    phone: str
    password: str


# Схема для ответа API
class UserResponse(UserBase):
    """Схема для ответа"""
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True  # для совместимости с SQLAlchemy моделями


class LoginResponse(BaseModel):
    """Схема ответа при входе"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse  # Используем полную схему пользователя

class Token(BaseModel):
    """Схема JWT токена (упрощенная)"""
    access_token: str
    token_type: str = "bearer"