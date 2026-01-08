from app.repositories.user_repo import InMemoryUserRepository

def test_repository_can_find_existing_user():
    # Arrange (Подготовка)
    repo = InMemoryUserRepository()
    
    # Act (Действие)
    user = repo.get_user_by_username("admin")
    
    # Assert (Проверка)
    assert user is not None
    assert user.username == "admin"
    assert user.id == 1

def test_repository_returns_none_for_unknown_user():
    # Arrange
    repo = InMemoryUserRepository()
    
    # Act
    user = repo.get_user_by_username("ghost_user")
    
    # Assert
    assert user is None