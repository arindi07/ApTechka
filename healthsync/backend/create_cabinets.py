# create_cabinets.py
from app.core.database import engine
from sqlalchemy import text

def create_cabinets_table():
    try:
        with engine.connect() as conn:
            # Создаем таблицу cabinets
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS cabinets (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    name VARCHAR(100) NOT NULL,
                    description TEXT,
                    icon VARCHAR(50) DEFAULT '🏠',
                    color VARCHAR(7) DEFAULT '#2196F3',
                    is_default BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                )
            """))
            conn.commit()
            print("✓ Таблица cabinets создана!")
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    create_cabinets_table()