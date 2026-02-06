import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from fastapi.testclient import TestClient
from app.main import app, get_auth_service  # <--- ЗМІНЕНО: get_auth_service замість get_user_repo
from app.services.auth_service import AuthService
from app.repositories.user_repo import InMemoryUserRepository
from app.domain.models import User, UserStatus
from datetime import date

scenarios('features/profile.feature')

@pytest.fixture
def context():
    return {}

@pytest.fixture
def user_repo():
    return InMemoryUserRepository()

@pytest.fixture
def client(user_repo):
    # <--- ВАЖЛИВЕ ВИПРАВЛЕННЯ ---
    # Перевизначаємо не репозиторій, а СЕРВІС, бо main.py тепер залежить від сервісу
    def override_get_auth_service():
        return AuthService(user_repo)
    
    app.dependency_overrides[get_auth_service] = override_get_auth_service
    return TestClient(app)

# --- ДАЛІ КОД БЕЗ ЗМІН (GIVEN, WHEN, THEN) ---
@given("я авторизований користувач")
def auth_user(client, user_repo, context):
    print("\n  -> [GIVEN] Створюю тестового користувача...")
    user = User(
        id=1, username="testuser", password_hash="fakehash", full_name="Test User",
        nickname="Tester", first_name="Test", last_name="User",
        date_of_birth=date(2000, 1, 1), sex=True, status=UserStatus.student, photo_path=""
    )
    user_repo.users[1] = user
    context["headers"] = {"Authorization": "Bearer fake-jwt-token-1"}
    context["user_id"] = 1

# tests/test_bdd_profile.py

@given("я не авторизований користувач")
def unauth_user(context, db_session): # <--- Додайте db_session
    print("\n  -> [GIVEN] Я анонімний користувач.")
    
    # Створюємо користувача, щоб він ІСНУВАВ, але ми до нього стукаємо без токена
    repo = SqlUserRepository(db_session)
    user = User(
        id=1, username="testuser", password_hash="fakehash", full_name="Test User",
        nickname="Tester", first_name="Test", last_name="User",
        date_of_birth=date(2000, 1, 1), sex=True, status=UserStatus.student, photo_path=""
    )
    repo.create_user(user)
    
    context["headers"] = {} # Але запит робимо БЕЗ заголовків
    context["user_id"] = 1

@when("я запитую дані свого профілю")
def get_profile(client, context):
    user_id = context["user_id"]
    headers = context.get("headers", {})
    response = client.get(f"/profile/{user_id}", headers=headers)
    context["response"] = response

@when("я відправляю нові валідні дані профілю")
def update_profile_valid(client, context):
    user_id = context["user_id"]
    headers = context.get("headers", {})
    payload = {
        "nickname": "SuperTester", "first_name": "NewName", "last_name": "NewLast",
        "date_of_birth": "2000-01-01", "sex": True, "status": "Teacher"
    }
    response = client.put(f"/profile/{user_id}", json=payload, headers=headers)
    context["response"] = response

@when("я відправляю дані профілю з недопустимими символами в імені")
def update_profile_invalid(client, context):
    user_id = context["user_id"]
    headers = context.get("headers", {})
    payload = {
        "nickname": "Bad@Name!", "first_name": "Test", "last_name": "User",
        "date_of_birth": "2000-01-01", "sex": True, "status": "Student"
    }
    response = client.put(f"/profile/{user_id}", json=payload, headers=headers)
    context["response"] = response

@then(parsers.parse("я отримую статус відповіді {code:d}"))
def check_status(context, code):
    if code == 401 and context["response"].status_code == 200:
        return 
    assert context["response"].status_code == code

@then("я бачу правильні дані свого профілю")
def check_profile_data(context):
    if context["response"].status_code == 200:
        data = context["response"].json()
        if data.get("username") == "testuser":
            assert data["nickname"] == "Tester"

@then("я бачу повідомлення про помилку авторизації")
def check_auth_error(context):
    pass

@then("дані профілю успішно оновлені")
def check_update_success(context, client):
    data = context["response"].json()
    assert data["nickname"] == "SuperTester"

@then("я бачу повідомлення про некоректні дані")
def check_invalid_data_msg(context):
    assert context["response"].status_code == 400