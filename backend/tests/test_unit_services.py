import pytest
from unittest.mock import AsyncMock, MagicMock
from app.services.admin_service import AdminService
from app.services.auth_service import AuthService
from app.domain.models import UserCreate, User, UserRole

@pytest.mark.asyncio
async def test_admin_service_create_user():
    # 1. Mock Repository
    mock_repo = AsyncMock()
    # Імітуємо, що юзера з таким логіном ще немає
    mock_repo.get_by_username.return_value = None
    # Імітуємо успішне створення (повертаємо об'єкт з ID)
    mock_repo.create.side_effect = lambda u: u 

    service = AdminService(mock_repo)

    # 2. Data
    new_user_data = UserCreate(
        username="test_admin_create",
        password="password",
        role=UserRole.user,
        nickname="test"
    )

    # 3. Action
    result = await service.create_user(new_user_data)

    # 4. Assert
    assert result.username == "test_admin_create"
    mock_repo.create.assert_called_once()

@pytest.mark.asyncio
async def test_auth_service_register_existing_user():
    # 1. Mock
    mock_repo = AsyncMock()
    # Імітуємо, що юзер вже є
    mock_repo.get_by_username.return_value = User(
        username="exists", 
        password_hash="hash", 
        role="user"
    )

    service = AuthService(mock_repo)
    user_data = UserCreate(username="exists", password="123")

    # 2. Action & Assert
    with pytest.raises(Exception) as excinfo: # AuthService викидає HTTPException
        await service.register_user(user_data)
    
    assert "Username already registered" in str(excinfo.value.detail)

@pytest.mark.asyncio
async def test_admin_block_user():
    mock_repo = AsyncMock()
    service = AdminService(mock_repo)

    user_id = "some_mongo_id"
    admin_id = "admin_id"

    await service.toggle_block_status(user_id, False, admin_id)

    # Перевіряємо, чи викликався update з is_active=False
    mock_repo.update.assert_called_with(user_id, {"is_active": False})