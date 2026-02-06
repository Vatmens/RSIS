from app.repositories.user_repo import InMemoryUserRepository
from app.domain.models import User, UserStatus
from datetime import date

def test_repository_can_find_existing_user():
    print("\n[DAL TEST] Перевірка пошуку існуючого користувача...")
    repo = InMemoryUserRepository()
    user = User(
        id=99, username="exists", password_hash="123", full_name="Existing User",
        nickname="E", first_name="T", last_name="U", date_of_birth=date(2000,1,1),
        sex=True, status=UserStatus.student, photo_path=""
    )
    repo.users[99] = user
    
    found_user = repo.get_user_by_username("exists")
    assert found_user is not None
    assert found_user.id == 99
    print("[DAL TEST] -> Успіх!")

def test_repository_returns_none_for_unknown_user():
    print("\n[DAL TEST] Перевірка пошуку неіснуючого користувача...")
    repo = InMemoryUserRepository()
    found_user = repo.get_user_by_username("ghost")
    assert found_user is None
    print("[DAL TEST] -> Успіх!")