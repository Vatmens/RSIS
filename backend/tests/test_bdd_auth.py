import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from fastapi.testclient import TestClient
from app.domain.models import User, UserStatus
from datetime import date

# ВАЖЛИВО: Імпортуємо get_auth_service
from app.main import app, get_auth_service
from app.services.auth_service import AuthService
from app.repositories.user_repo import InMemoryUserRepository

# Підключаємо файл сценаріїв
scenarios('features/auth.feature')

@pytest.fixture
def context():
    return {}

@pytest.fixture
def user_repo():
    # Використовуємо InMemory для ізоляції тестів
    return InMemoryUserRepository()

@pytest.fixture
def client(user_repo):
    # ПІДМІНЯЄМО СЕРВІС, а не репозиторій
    def override_get_auth_service():
        return AuthService(user_repo)
    
    app.dependency_overrides[get_auth_service] = override_get_auth_service
    return TestClient(app)

# --- STEPS ---

@given("користувач зареєстрований з логіном 'testuser' і паролем 'password'")
def register_user(user_repo):
    user = User(
        id=1, username="testuser", password_hash="password", 
        nickname="Tester", first_name="Test", last_name="User",
        date_of_birth=date(2000, 1, 1), sex=True, status=UserStatus.student, photo_path=""
    )
    user_repo.create_user(user)

@when("я відправляю валідні дані для входу")
def login_valid(client, context):
    response = client.post("/login", json={"username": "testuser", "password": "password"})
    context["response"] = response

@when("я відправляю невірний пароль")
def login_invalid_pass(client, context):
    response = client.post("/login", json={"username": "testuser", "password": "WRONG_PASSWORD"})
    context["response"] = response

@when("я відправляю неіснуючий логін")
def login_invalid_user(client, context):
    response = client.post("/login", json={"username": "ghost", "password": "password"})
    context["response"] = response

@then("я отримую токен авторизації")
def check_token(context):
    assert context["response"].status_code == 200
    assert "token" in context["response"].json()

@then(parsers.parse("я отримую помилку авторизації {code:d}"))
def check_error(context, code):
    assert context["response"].status_code == code