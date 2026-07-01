# create_tables.py
from app.core.database import engine, Base
from app.models import User  # Импортируем через __init__.py


def create_tables():
    """Создает все таблицы в базе данных"""
    print("Создание таблиц в базе данных...")

    # SQLAlchemy создаст все таблицы, которые есть в Base.metadata
    Base.metadata.create_all(bind=engine)

    print("✓ Таблицы успешно созданы!")
    print("  - Таблица users")


def drop_tables():
    """Удаляет все таблицы (осторожно!)"""
    answer = input("Вы уверены? Это удалит все данные! (yes/no): ")
    if answer.lower() == 'yes':
        Base.metadata.drop_all(bind=engine)
        print("✓ Таблицы удалены")


if __name__ == "__main__":
    create_tables()
    # drop_tables()  # раскомментируйте, если нужно удалить таблицы