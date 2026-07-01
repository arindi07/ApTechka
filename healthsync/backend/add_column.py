# add_column.py
from app.core.database import engine
from sqlalchemy import text


def add_cabinet_column():
    try:
        with engine.connect() as conn:
            # Проверяем, существует ли колонка
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='medicines' AND column_name='cabinet_id'
            """))
            exists = result.fetchone()

            if not exists:
                conn.execute(text("""
                    ALTER TABLE medicines 
                    ADD COLUMN cabinet_id INTEGER REFERENCES cabinets(id) ON DELETE SET NULL
                """))
                conn.commit()
                print("✓ Колонка cabinet_id добавлена!")
            else:
                print("Колонка cabinet_id уже существует")
    except Exception as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    add_cabinet_column()