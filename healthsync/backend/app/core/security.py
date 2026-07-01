# backend/app/core/security.py
from datetime import datetime, timedelta
from typing import Optional
from passlib.context import CryptContext
from jose import JWTError, jwt
from app.core.config import settings

# Настройка для хеширования паролей с явным указанием схемы
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12  # количество раундов хеширования
)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Проверяет, соответствует ли обычный пароль хешу
    """
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        print(f"Ошибка проверки пароля: {e}")
        return False


def get_password_hash(password: str) -> str:
    """
    Создает хеш пароля
    Если пароль слишком длинный, обрезаем до 72 символов
    """
    # bcrypt имеет ограничение в 72 байта
    if len(password.encode('utf-8')) > 72:
        password = password[:60]  # обрезаем до безопасной длины
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Создает JWT токен для авторизации
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def verify_token(token: str):
    """
    Проверяет JWT токен и возвращает данные
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError as e:
        print(f"Ошибка проверки токена: {e}")
        return None


# Для тестирования
if __name__ == "__main__":
    # Тест хеширования
    password = "password123"
    hashed = get_password_hash(password)
    print(f"Пароль: {password}")
    print(f"Хеш: {hashed}")
    print(f"Проверка: {verify_password(password, hashed)}")

    # Тест токена
    token = create_access_token({"sub": "1"})
    print(f"\nТокен: {token}")
    print(f"Проверка токена: {verify_token(token)}")