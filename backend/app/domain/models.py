from pydantic import BaseModel, Field, EmailStr, BeforeValidator
from typing import Optional, List
from datetime import datetime
from enum import Enum
from typing_extensions import Annotated

# --- Helper для роботи з ObjectId ---
# Перетворює ObjectId в рядок для Pydantic
PyObjectId = Annotated[str, BeforeValidator(str)]

# --- Enums ---
class UserRole(str, Enum):
    user = "user"
    admin = "admin"

class UserStatus(str, Enum):
    student = "student"
    teacher = "teacher"

# --- DB Models (Documents for MongoDB) ---

class User(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    username: str
    password_hash: str
    email: Optional[str] = None
    nickname: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    sex: Optional[bool] = None # True - Male, False - Female
    status: Optional[UserStatus] = UserStatus.student
    photo_path: Optional[str] = None
    
    # Поля для Лаб 4
    role: UserRole = UserRole.user
    is_active: bool = True

class Note(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    user_id: str # Зберігаємо ID власника як рядок (ObjectId str)
    title: str
    content: Optional[str] = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None

# --- DTOs (Data Transfer Objects) для API ---

# 1. Авторизація (Ті, яких не вистачало)
class UserLogin(BaseModel):
    username: str
    password: str

class AuthResponse(BaseModel):
    token: str
    message: str
    # Можна додати username або role, якщо треба на фронті відразу

# 2. Створення/Реєстрація
class UserCreate(BaseModel):
    username: str
    password: str
    role: UserRole = UserRole.user
    nickname: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None

# 3. Оновлення профілю самим користувачем
class UserProfileUpdate(BaseModel):
    nickname: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    sex: Optional[bool] = None
    photo_path: Optional[str] = None

# 4. Оновлення адміном (включає роль і статус)
class UserUpdateAdmin(BaseModel):

    username: Optional[str] = None
    email: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None
    
    # --- Додані поля ---
    nickname: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    sex: Optional[bool] = None
    status: Optional[UserStatus] = None

# 5. Нотатки
class NoteCreate(BaseModel):
    title: str
    content: Optional[str] = ""

class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

