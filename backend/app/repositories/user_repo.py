from typing import Optional
from app.domain.models import User

# Абстракція (Інтерфейс)
class IUserRepository:
    def get_user_by_username(self, username: str) -> Optional[User]:
        raise NotImplementedError

# Реалізація (In-Memory Database для початку)
class InMemoryUserRepository(IUserRepository):
    def __init__(self):
        # Імітація бази даних
        self.users = [
            User(id=1, username="admin", password_hash="12345", full_name="Admin User"),
            User(id=2, username="student", password_hash="pass", full_name="Ivan Student")
        ]

    def get_user_by_username(self, username: str) -> Optional[User]:
        for user in self.users:
            if user.username == username:
                return user
        return None