from app.domain.models import User

class IUserRepository:
    def get_user_by_username(self, username: str): raise NotImplementedError
    def get_user_by_id(self, user_id: int): raise NotImplementedError
    def update_user(self, user: User): raise NotImplementedError

class InMemoryUserRepository(IUserRepository):
    def __init__(self):
        # Добавляем данные по умолчанию
        self.users = {
            1: User(id=1, username="admin", password_hash="12345", full_name="Admin User", nickname="SuperAdmin")
        }

    def get_user_by_username(self, username: str):
        for user in self.users.values():
            if user.username == username:
                return user
        return None

    def get_user_by_id(self, user_id: int):
        return self.users.get(user_id)

    def update_user(self, user: User):
        self.users[user.id] = user
        return user