from app.domain.models import UserLogin, AuthResponse
from app.repositories.user_repo import IUserRepository
import logging

# Налаштування логування (Вимога )
logger = logging.getLogger("auth_service")

class AuthService:
    def __init__(self, user_repo: IUserRepository):
        self.user_repo = user_repo

    def authenticate(self, credentials: UserLogin) -> AuthResponse:
        logger.info(f"Спроба входу користувача: {credentials.username}")
        
        user = self.user_repo.get_user_by_username(credentials.username)
        
        if not user:
            logger.warning(f"Користувача {credentials.username} не знайдено")
            raise ValueError("Invalid username or password")
            
        if user.password_hash != credentials.password:
            logger.warning(f"Невірний пароль для {credentials.username}")
            raise ValueError("Invalid username or password")
            
        logger.info(f"Успішний вхід: {credentials.username}")
        # Тут зазвичай генерується JWT, для прикладу повертаємо фейк-токен
        return AuthResponse(token=f"fake-jwt-token-{user.id}", message="Login successful")