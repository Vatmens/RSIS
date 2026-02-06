from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import datetime

class UserEntity(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    
    # Профіль
    nickname = Column(String)
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    date_of_birth = Column(Date, nullable=True)
    sex = Column(Boolean, default=False)
    status = Column(String, nullable=True) # Зберігаємо Enum як рядок
    photo_path = Column(String, nullable=True)

    # Зв'язок з нотатками
    notes = relationship("NoteEntity", back_populates="owner")

class NoteEntity(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    content = Column(String)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, nullable=True)
    
    # Зовнішній ключ на користувача
    user_id = Column(Integer, ForeignKey("users.id"))

    # Зв'язок назад
    owner = relationship("UserEntity", back_populates="notes")