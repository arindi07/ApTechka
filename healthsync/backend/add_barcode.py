# add_barcode.py
from app.core.database import engine
from sqlalchemy import text


def add_barcode_column():
    try:
        with engine.connect() as conn:
            # Проверяем, существует ли колонка
            result = conn.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='medicines' AND column_name='barcode'
            """))
            exists = result.fetchone()

            if not exists:
                conn.execute(text("ALTER TABLE medicines ADD COLUMN barcode VARCHAR(100)"))
                conn.commit()
                print("✓ Колонка barcode добавлена!")
            else:
                print("Колонка barcode уже существует")
    except Exception as e:
        print(f"Ошибка: {e}")


if __name__ == "__main__":
    add_barcode_column()