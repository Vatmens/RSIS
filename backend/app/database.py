from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Створюємо файл бази даних "sql_app.db" у поточній папці
SQLALCHEMY_DATABASE_URL = "sqlite:///./sql_app.db"

# Створюємо двигун (check_same_thread потрібен тільки для SQLite)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Створюємо фабрику сесій (це як "з'єднання" з базою)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовий клас для наших моделей (таблиць)
Base = declarative_base()

# Функція для отримання сесії (використовуватимемо в main.py)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()