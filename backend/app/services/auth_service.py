import logging
import os
import shutil
import re 
from fastapi import UploadFile
from app.domain.models import UserLogin, AuthResponse, User, UserProfileUpdate
from app.repositories.user_repo import IUserRepository

# Налаштовуємо логер
logger = logging.getLogger("AuthService")

class AuthService:
    def __init__(self, user_repo: IUserRepository):
        self.user_repo = user_repo

    # ---------------------------
    # ЛОГІКА ЛАБОРАТОРНОЇ №1 (Вхід)
    # ---------------------------
    def authenticate(self, credentials: UserLogin) -> AuthResponse:
        logger.info(f"Спроба входу користувача: '{credentials.username}'")
        
        user = self.user_repo.get_user_by_username(credentials.username)
        
        if not user:
            logger.warning(f"Невдалий вхід: Користувача '{credentials.username}' не знайдено")
            raise ValueError("Invalid username or password")
            
        if user.password_hash != credentials.password:
            logger.warning(f"Невдалий вхід: Невірний пароль для '{credentials.username}'")
            raise ValueError("Invalid username or password")
            
        logger.info(f"Успішний вхід користувача: '{credentials.username}'")
        return AuthResponse(token=f"fake-jwt-token-{user.id}", message="Login successful")

    # ---------------------------
    # ЛОГІКА ЛАБОРАТОРНОЇ №2 (Профіль)
    # ---------------------------
    def get_profile(self, user_id: int) -> User:
        user = self.user_repo.get_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        return user

    def update_profile(self, user_id: int, data: UserProfileUpdate) -> User:
        # Валідація: Nickname обов'язковий (пункт 4а з прецеденту)
        if not data.nickname or not data.nickname.strip():
             raise ValueError("Nickname is required")

        # --- 2. ДОДАЙТЕ ЦЮ ПЕРЕВІРКУ (щоб пройшов тест на валидацію) ---
        if not re.match(r"^[a-zA-Z0-9_]+$", data.nickname):
            raise ValueError("Nickname contains invalid characters")

        user = self.get_profile(user_id)
        
        # Оновлення полів
        user.nickname = data.nickname
        user.first_name = data.first_name
        user.last_name = data.last_name
        user.date_of_birth = data.date_of_birth
        user.sex = data.sex
        user.status = data.status
        
        updated_user = self.user_repo.update_user(user)
        logger.info(f"Профіль користувача {user_id} оновлено")
        return updated_user

    async def update_avatar(self, user_id: int, file: UploadFile) -> User:
        # Валідація формату (пункт 5б)
        if file.content_type not in ["image/jpeg", "image/png"]:
            raise ValueError("Only image files are allowed")

        # Валідація розміру (пункт 5а)
        file.file.seek(0, os.SEEK_END)
        file_size = file.file.tell()
        file.file.seek(0) # Повертаємо курсор на початок

        if file_size > 1 * 1024 * 1024: # 1 MB
            raise ValueError("Maximum size: 1 MB")

        # Збереження файлу
        upload_dir = "uploads/profiles"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Отримуємо розширення файлу
        extension = file.filename.split(".")[-1]
        # Формуємо ім'я: 1_avatar.jpg (завжди перезаписуватиме старе фото юзера 1)
        file_path = f"{upload_dir}/{user_id}_avatar.{extension}"
        
        with open(file_path, "wb+") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Оновлюємо шлях в БД
        user = self.get_profile(user_id)
        user.photo_path = file_path
        
        updated_user = self.user_repo.update_user(user)
        logger.info(f"Фото профілю користувача {user_id} оновлено")
        return updated_user