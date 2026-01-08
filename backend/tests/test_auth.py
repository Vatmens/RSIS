import pytest
from app.services.auth_service import AuthService
from app.domain.models import User, UserLogin
from app.repositories.user_repo import IUserRepository

class MockUserRepo(IUserRepository):
    def get_user_by_username(self, username: str):
        if username == "admin":
            return User(id=1, username="admin", password_hash="12345", full_name="Admin")
        return None

def test_authenticate_success_message():
    print("\n\n[UNIT TEST] Тест успішного входу...")
    repo = MockUserRepo()
    service = AuthService(repo)
    creds = UserLogin(username="admin", password="12345")
    
    print("[UNIT TEST] Виклик service.authenticate()...")
    response = service.authenticate(creds)
    
    assert response.message == "Login successful"
    print("[UNIT TEST] -> Успіх! Повідомлення коректне.")

def test_authenticate_fail_message():
    print("\n\n[UNIT TEST] Тест входу з неправильним паролем...")
    repo = MockUserRepo()
    service = AuthService(repo)
    creds = UserLogin(username="admin", password="wrong_pass")
    
    print("[UNIT TEST] Очікуємо помилку ValueError...")
    with pytest.raises(ValueError) as excinfo:
        service.authenticate(creds)
    
    assert str(excinfo.value) == "Invalid username or password"
    print(f"[UNIT TEST] -> Успіх! Отримано очікувану помилку: {excinfo.value}")