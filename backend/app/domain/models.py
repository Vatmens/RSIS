from pydantic import BaseModel, ConfigDict, field_validator # ConfigDict для нових версій Pydantic v2
from typing import Optional, List
from datetime import date, datetime
from enum import Enum

# Value Object для Статуса (DDD)
class UserStatus(str, Enum):
    student = "Student"
    teacher = "Teacher"

# 1. User Models
class User(BaseModel):
    id: int
    username: str
    password_hash: str
    nickname: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    sex: Optional[bool] = False
    status: Optional[UserStatus] = None
    photo_path: Optional[str] = None

    # ВАЖЛИВО: Дозволяє Pydantic читати дані з SQLAlchemy об'єктів
    model_config = ConfigDict(from_attributes=True)

# Модель для приёма данных с фронтенда (DTO)
class UserProfileUpdate(BaseModel):
    nickname: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: date
    sex: bool
    status: UserStatus

class UserLogin(BaseModel):
    username: str
    password: str

class AuthResponse(BaseModel):
    token: str
    message: str

class Note(BaseModel):
    id: int
    user_id: int
    title: str
    content: str
    created_at: datetime
    updated_at: Optional[datetime] = None

    # ВАЖЛИВО:
    model_config = ConfigDict(from_attributes=True)

class NoteCreate(BaseModel):
    title: str
    content: str

class NoteUpdate(BaseModel):
    title: str
    content: str