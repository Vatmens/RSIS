from abc import ABC, abstractmethod
from typing import Optional, Dict
from sqlalchemy.orm import Session
from app.domain.entities import UserEntity
from app.domain.models import User as UserModel

# --- ІНТЕРФЕЙС ---
class IUserRepository(ABC):
    @abstractmethod
    def get_user_by_username(self, username: str) -> Optional[UserEntity]:
        pass

    @abstractmethod
    def get_user_by_id(self, user_id: int) -> Optional[UserEntity]:
        pass

    @abstractmethod
    def create_user(self, user_data: UserModel):
        pass

    @abstractmethod
    def update_user(self, user_entity: UserEntity):
        pass

# --- SQL РЕАЛІЗАЦІЯ (ДЛЯ MAIN.PY) ---
class SqlUserRepository(IUserRepository):
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_username(self, username: str) -> Optional[UserEntity]:
        return self.db.query(UserEntity).filter(UserEntity.username == username).first()

    def get_user_by_id(self, user_id: int) -> Optional[UserEntity]:
        return self.db.query(UserEntity).filter(UserEntity.id == user_id).first()

    def create_user(self, user_data: UserModel):
        db_user = UserEntity(
            username=user_data.username,
            password_hash=user_data.password_hash,
            nickname=user_data.nickname,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            date_of_birth=user_data.date_of_birth,
            sex=user_data.sex,
            status=user_data.status,
            photo_path=user_data.photo_path
        )
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def update_user(self, user_entity: UserEntity):
        self.db.commit()
        self.db.refresh(user_entity)
        return user_entity

# --- IN-MEMORY РЕАЛІЗАЦІЯ (ДЛЯ ТЕСТІВ) ---
class InMemoryUserRepository(IUserRepository):
    def __init__(self):
        self.users: Dict[int, UserModel] = {} # Зберігаємо Pydantic моделі, але імітуємо поведінку

    def get_user_by_username(self, username: str) -> Optional[UserModel]:
        for user in self.users.values():
            if user.username == username:
                return user
        return None

    def get_user_by_id(self, user_id: int) -> Optional[UserModel]:
        return self.users.get(user_id)

    def create_user(self, user: UserModel):
        # Для тестів просто зберігаємо
        self.users[user.id] = user
        return user

    def update_user(self, user: UserModel):
        self.users[user.id] = user
        return user