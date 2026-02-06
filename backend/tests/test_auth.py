import pytest
from app.services.auth_service import AuthService
from app.domain.models import User, UserLogin, UserStatus
from app.repositories.user_repo import InMemoryUserRepository
from datetime import date

# ЦЕ ЮНІТ-ТЕСТИ (без .feature файлів)

@pytest.fixture
def mock_repo():
    repo = InMemoryUserRepository()
    user = User(
        id=1, username="test", password_hash="pass", nickname="T",
        first_name="T", last_name="U", date_of_birth=date(2000,1,1),
        sex=True, status=UserStatus.student, photo_path=""
    )
    repo.create_user(user)
    return repo

@pytest.fixture
def auth_service(mock_repo):
    return AuthService(mock_repo)

def test_authenticate_success(auth_service):
    print("\n[UNIT] Перевірка успішного входу")
    login_data = UserLogin(username="test", password="pass")
    response = auth_service.authenticate(login_data)
    assert response.message == "Login successful"
    assert "fake-jwt-token" in response.token

def test_authenticate_wrong_password(auth_service):
    print("\n[UNIT] Перевірка невірного паролю")
    login_data = UserLogin(username="test", password="wrong")
    with pytest.raises(ValueError) as exc:
        auth_service.authenticate(login_data)
    assert "Invalid username or password" in str(exc.value)

def test_authenticate_unknown_user(auth_service):
    print("\n[UNIT] Перевірка неіснуючого користувача")
    login_data = UserLogin(username="ghost", password="pass")
    with pytest.raises(ValueError) as exc:
        auth_service.authenticate(login_data)
    assert "Invalid username or password" in str(exc.value)