import pytest
from pytest_bdd import scenarios, given, when, then, parsers
from app.services.auth_service import AuthService
from app.domain.models import UserLogin
from app.repositories.user_repo import InMemoryUserRepository

scenarios('features/login.feature')

@pytest.fixture
def repo():
    return InMemoryUserRepository()

@pytest.fixture
def service(repo):
    return AuthService(repo)

@pytest.fixture
def context():
    return {'response': None, 'error': None}

# --- Steps с принтами ---

@given(parsers.parse('a user with username "{username}" and password "{password}" exists'))
def ensure_user_exists(repo, username, password):
    print(f"\n[TEST STEP] Перевірка: чи існує користувач {username} у базі...")
    user = repo.get_user_by_username(username)
    assert user is not None
    print(f"[TEST STEP] -> Користувач {username} знайдений.")

@when(parsers.parse('I send a login request with "{username}" and "{password}"'))
def attempt_login(service, context, username, password):
    print(f"[TEST STEP] Дія: Відправляю запит входу для {username} з паролем '****'...")
    try:
        creds = UserLogin(username=username, password=password)
        context['response'] = service.authenticate(creds)
        context['error'] = None
        print("[TEST STEP] -> Запит успішний, отримано відповідь.")
    except Exception as e:
        context['response'] = None
        context['error'] = e
        print(f"[TEST STEP] -> Отримано помилку: {e}")

@then('I should receive a valid token')
def check_token_presence(context):
    print("[TEST STEP] Перевірка: чи є токен у відповіді...")
    assert context['response'] is not None
    assert context['response'].token.startswith("fake-jwt-token")
    print("[TEST STEP] -> Токен валідний.")

@then(parsers.parse('the response should contain the message "{expected_message}"'))
def check_success_message(context, expected_message):
    print(f"[TEST STEP] Перевірка: чи повідомлення дорівнює '{expected_message}'...")
    assert context['response'] is not None
    assert context['response'].message == expected_message
    print("[TEST STEP] -> Повідомлення співпадає.")

@then('the system should raise an error')
def check_error_occured(context):
    print("[TEST STEP] Перевірка: чи виникла помилка...")
    assert context['error'] is not None
    print("[TEST STEP] -> Помилка зафіксована.")

@then(parsers.parse('the error message should be "{expected_error}"'))
def check_error_message(context, expected_error):
    print(f"[TEST STEP] Перевірка: текст помилки має бути '{expected_error}'...")
    assert str(context['error']) == expected_error
    print("[TEST STEP] -> Текст помилки правильний.")