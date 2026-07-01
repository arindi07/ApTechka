# test_data.py - добавляем тестовые данные
from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash


def add_test_user():
    """Добавляет тестового пользователя"""
    db = SessionLocal()

    try:
        # Проверяем, есть ли уже такой пользователь
        existing_user = db.query(User).filter(User.phone == "+79161234567").first()

        if existing_user:
            print("Тестовый пользователь уже существует")
            print(f"  ID: {existing_user.id}")
            print(f"  Имя: {existing_user.full_name}")
            print(f"  Телефон: {existing_user.phone}")
            return

        # Создаем тестового пользователя
        test_user = User(
            phone="+79161234567",
            email="test@example.com",
            full_name="Иван Петров",
            hashed_password=get_password_hash("password123")
        )

        db.add(test_user)
        db.commit()

        print("✓ Тестовый пользователь создан!")
        print(f"  Телефон: +79161234567")
        print(f"  Пароль: password123")

    except Exception as e:
        print(f"Ошибка: {e}")
        db.rollback()
    finally:
        db.close()


def list_users():
    """Показывает всех пользователей"""
    db = SessionLocal()
    users = db.query(User).all()

    print(f"\nВсего пользователей: {len(users)}")
    for user in users:
        print(f"  - ID: {user.id}, {user.full_name} ({user.phone})")

    db.close()


if __name__ == "__main__":
    add_test_user()
    list_users()