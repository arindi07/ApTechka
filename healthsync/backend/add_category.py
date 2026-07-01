# add_category.py
from app.core.database import engine
from sqlalchemy import text


def add_category_column():
    try:
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='medicines' AND column_name='category'
            """))
            exists = result.fetchone()

            if not exists:
                conn.execute(text("ALTER TABLE medicines ADD COLUMN category VARCHAR(100)"))
                conn.commit()
                print("✓ Колонка category добавлена!")
            else:
                print("Колонка category уже существует")
    except Exception as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    add_category_column()