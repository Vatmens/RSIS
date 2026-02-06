from pydantic import BaseModel
from typing import Optional
from datetime import date
from enum import Enum

# Value Object для Статуса (DDD)
class UserStatus(str, Enum):
    student = "Student"
    teacher = "Teacher"

class User(BaseModel):
    id: int
    username: str
    password_hash: str
    full_name: str
    # Новые поля
    nickname: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    sex: Optional[bool] = False  # True = Male, False = Female
    status: Optional[UserStatus] = None
    photo_path: Optional[str] = None  # Ссылка на фото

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