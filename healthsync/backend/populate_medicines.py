# populate_medicines.py
from app.core.database import SessionLocal
from app.models.medicine import Medicine
from app.models.user import User
from datetime import date, timedelta
import random

# База лекарств с категориями
MEDICINES_DB = [
    # Обезболивающие
    {"name": "Нурофен", "category": "Обезболивающее", "unit": "таб", "description": "Ибупрофен 200мг"},
    {"name": "Анальгин", "category": "Обезболивающее", "unit": "таб", "description": "Метамизол натрия 500мг"},
    {"name": "Кетанов", "category": "Обезболивающее", "unit": "таб", "description": "Кеторолак 10мг"},
    {"name": "Спазмалгон", "category": "Обезболивающее", "unit": "таб", "description": "Спазмолитик + анальгетик"},
    {"name": "Пенталгин", "category": "Обезболивающее", "unit": "таб", "description": "Комбинированный анальгетик"},
    {"name": "Диклофенак", "category": "Обезболивающее", "unit": "таб", "description": "НПВС"},
    {"name": "Ибупрофен", "category": "Обезболивающее", "unit": "таб", "description": "400мг"},
    {"name": "Найз", "category": "Обезболивающее", "unit": "таб", "description": "Нимесулид 100мг"},
    {"name": "Вольтарен", "category": "Обезболивающее", "unit": "таб", "description": "Диклофенак натрия"},
    {"name": "Мовалис", "category": "Обезболивающее", "unit": "таб", "description": "Мелоксикам 15мг"},

    # Жаропонижающие
    {"name": "Парацетамол", "category": "Жаропонижающее", "unit": "таб", "description": "500мг"},
    {"name": "Панадол", "category": "Жаропонижающее", "unit": "таб", "description": "Парацетамол 500мг"},
    {"name": "Эффералган", "category": "Жаропонижающее", "unit": "таб", "description": "Шипучие таблетки"},
    {"name": "Терафлю", "category": "Жаропонижающее", "unit": "пор", "description": "От простуды"},
    {"name": "Колдрекс", "category": "Жаропонижающее", "unit": "пор", "description": "От гриппа и простуды"},
    {"name": "Фервекс", "category": "Жаропонижающее", "unit": "пор", "description": "От простуды"},
    {"name": "Ринза", "category": "Жаропонижающее", "unit": "капс", "description": "От простуды"},
    {"name": "Антигриппин", "category": "Жаропонижающее", "unit": "пор", "description": "От гриппа"},

    # Для желудка
    {"name": "Мезим", "category": "Для желудка", "unit": "таб", "description": "Панкреатин 10000"},
    {"name": "Фестал", "category": "Для желудка", "unit": "таб", "description": "Ферменты"},
    {"name": "Креон", "category": "Для желудка", "unit": "капс", "description": "Панкреатин 25000"},
    {"name": "Панкреатин", "category": "Для желудка", "unit": "таб", "description": "Ферменты"},
    {"name": "Алмагель", "category": "Для желудка", "unit": "сусп", "description": "От изжоги"},
    {"name": "Фосфалюгель", "category": "Для желудка", "unit": "гель", "description": "Антацид"},
    {"name": "Маалокс", "category": "Для желудка", "unit": "сусп", "description": "От изжоги"},
    {"name": "Омез", "category": "Для желудка", "unit": "капс", "description": "Омепразол"},
    {"name": "Нольпаза", "category": "Для желудка", "unit": "таб", "description": "Пантопразол"},
    {"name": "Гастал", "category": "Для желудка", "unit": "таб", "description": "Антацид"},
    {"name": "Смекта", "category": "Для желудка", "unit": "пор", "description": "При диарее"},
    {"name": "Лоперамид", "category": "Для желудка", "unit": "капс", "description": "От диареи"},

    # Сердечно-сосудистые
    {"name": "Корвалол", "category": "Сердечно-сосудистые", "unit": "кап", "description": "Успокаивающее"},
    {"name": "Валидол", "category": "Сердечно-сосудистые", "unit": "таб", "description": "При болях в сердце"},
    {"name": "Валокордин", "category": "Сердечно-сосудистые", "unit": "кап", "description": "Успокаивающее"},
    {"name": "Аспирин Кардио", "category": "Сердечно-сосудистые", "unit": "таб", "description": "Разжижение крови"},
    {"name": "Кардиомагнил", "category": "Сердечно-сосудистые", "unit": "таб", "description": "Аспирин + магний"},
    {"name": "Эналаприл", "category": "Сердечно-сосудистые", "unit": "таб", "description": "От давления"},
    {"name": "Лозартан", "category": "Сердечно-сосудистые", "unit": "таб", "description": "От давления"},
    {"name": "Амлодипин", "category": "Сердечно-сосудистые", "unit": "таб", "description": "От давления"},
    {"name": "Конкор", "category": "Сердечно-сосудистые", "unit": "таб", "description": "Бисопролол"},
    {"name": "Атенолол", "category": "Сердечно-сосудистые", "unit": "таб", "description": "Бета-блокатор"},

    # Антибиотики
    {"name": "Амоксициллин", "category": "Антибиотики", "unit": "капс", "description": "Пенициллин"},
    {"name": "Амоксиклав", "category": "Антибиотики", "unit": "таб",
     "description": "Амоксициллин + клавулановая кислота"},
    {"name": "Азитромицин", "category": "Антибиотики", "unit": "капс", "description": "Макролид"},
    {"name": "Сумамед", "category": "Антибиотики", "unit": "капс", "description": "Азитромицин"},
    {"name": "Ципрофлоксацин", "category": "Антибиотики", "unit": "таб", "description": "Фторхинолон"},
    {"name": "Доксициклин", "category": "Антибиотики", "unit": "капс", "description": "Тетрациклин"},
    {"name": "Клацид", "category": "Антибиотики", "unit": "таб", "description": "Кларитромицин"},
    {"name": "Флемоксин", "category": "Антибиотики", "unit": "таб", "description": "Амоксициллин"},
    {"name": "Цефтриаксон", "category": "Антибиотики", "unit": "пор", "description": "Цефалоспорин"},
    {"name": "Левофлоксацин", "category": "Антибиотики", "unit": "таб", "description": "Фторхинолон"},

    # Противовирусные
    {"name": "Арбидол", "category": "Противовирусные", "unit": "капс", "description": "Умифеновир"},
    {"name": "Кагоцел", "category": "Противовирусные", "unit": "таб", "description": "Противовирусное"},
    {"name": "Ингавирин", "category": "Противовирусные", "unit": "капс", "description": "Противовирусное"},
    {"name": "Циклоферон", "category": "Противовирусные", "unit": "таб", "description": "Индуктор интерферона"},
    {"name": "Виферон", "category": "Противовирусные", "unit": "свечи", "description": "Интерферон"},
    {"name": "Ацикловир", "category": "Противовирусные", "unit": "таб", "description": "От герпеса"},
    {"name": "Тамифлю", "category": "Противовирусные", "unit": "капс", "description": "Осельтамивир"},
    {"name": "Ремантадин", "category": "Противовирусные", "unit": "таб", "description": "Противовирусное"},

    # Витамины
    {"name": "Компливит", "category": "Витамины", "unit": "таб", "description": "Мультивитамины"},
    {"name": "Супрадин", "category": "Витамины", "unit": "таб", "description": "Мультивитамины"},
    {"name": "Алфавит", "category": "Витамины", "unit": "таб", "description": "Мультивитамины"},
    {"name": "Витрум", "category": "Витамины", "unit": "таб", "description": "Мультивитамины"},
    {"name": "Аскорбиновая кислота", "category": "Витамины", "unit": "таб", "description": "Витамин С"},
    {"name": "Кальций Д3", "category": "Витамины", "unit": "таб", "description": "Кальций + витамин Д"},
    {"name": "Омега-3", "category": "Витамины", "unit": "капс", "description": "Рыбий жир"},
    {"name": "Магний В6", "category": "Витамины", "unit": "таб", "description": "Магний + витамин В6"},

    # Антигистаминные
    {"name": "Супрастин", "category": "Антигистаминные", "unit": "таб", "description": "Хлоропирамин"},
    {"name": "Лоратадин", "category": "Антигистаминные", "unit": "таб", "description": "Противоаллергическое"},
    {"name": "Зиртек", "category": "Антигистаминные", "unit": "кап", "description": "Цетиризин"},
    {"name": "Фенистил", "category": "Антигистаминные", "unit": "кап", "description": "Диметинден"},
    {"name": "Диазолин", "category": "Антигистаминные", "unit": "таб", "description": "Мебгидролин"},
    {"name": "Тавегил", "category": "Антигистаминные", "unit": "таб", "description": "Клемастин"},
    {"name": "Эриус", "category": "Антигистаминные", "unit": "таб", "description": "Дезлоратадин"},

    # Гормональные
    {"name": "Дюфастон", "category": "Гормональные", "unit": "таб", "description": "Дидрогестерон"},
    {"name": "Утрожестан", "category": "Гормональные", "unit": "капс", "description": "Прогестерон"},
    {"name": "L-тироксин", "category": "Гормональные", "unit": "таб", "description": "Левотироксин"},
    {"name": "Преднизолон", "category": "Гормональные", "unit": "таб", "description": "Глюкокортикостероид"},

    # Для кожи
    {"name": "Левомеколь", "category": "Для кожи", "unit": "мазь", "description": "Антибактериальная мазь"},
    {"name": "Пантенол", "category": "Для кожи", "unit": "спрей", "description": "Заживляющее"},
    {"name": "Спасатель", "category": "Для кожи", "unit": "мазь", "description": "Заживляющее"},
    {"name": "Бепантен", "category": "Для кожи", "unit": "мазь", "description": "Декспантенол"},
    {"name": "Фенистил гель", "category": "Для кожи", "unit": "гель", "description": "От зуда"},
    {"name": "Акридерм", "category": "Для кожи", "unit": "мазь", "description": "Гормональная мазь"},
]


def populate_catalog():
    db = SessionLocal()
    try:
        # Получаем первого пользователя
        user = db.query(User).first()
        if not user:
            print("Нет пользователей. Сначала зарегистрируйтесь!")
            return

        # Добавляем лекарства в справочник пользователя
        count = 0
        for med_data in MEDICINES_DB:
            existing = db.query(Medicine).filter(
                Medicine.user_id == user.id,
                Medicine.name == med_data["name"]
            ).first()

            if not existing:
                medicine = Medicine(
                    user_id=user.id,
                    name=med_data["name"],
                    category=med_data["category"],
                    unit=med_data["unit"],
                    description=med_data["description"],
                    quantity=random.randint(5, 50),
                    expiry_date=date.today() + timedelta(days=random.randint(30, 365))
                )
                db.add(medicine)
                count += 1

        db.commit()
        print(f"✅ Добавлено {count} лекарств в справочник!")

    except Exception as e:
        print(f"Ошибка: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    populate_catalog()