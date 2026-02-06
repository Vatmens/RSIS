import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from motor.motor_asyncio import AsyncIOMotorClient
from app.main import app
from app.database import MONGO_URL

# --- ВАЖЛИВО: Видаляємо фікстуру event_loop ---
# pytest-asyncio створить її автоматично з scope="session" 
# завдяки налаштуванню в pytest.ini

# 1. Клієнт для MongoDB (Тестова база)
# Використовуємо pytest_asyncio.fixture для асинхронних фікстур
@pytest_asyncio.fixture(scope="session")
async def test_db_client():
    client = AsyncIOMotorClient(MONGO_URL)
    yield client
    client.close()

# 2. Очищення бази перед кожним тестом
@pytest_asyncio.fixture(autouse=True)
async def clear_db(test_db_client):
    db = test_db_client["lab4_test_db"]
    # Очищаємо колекції
    await db["users"].delete_many({})
    await db["notes"].delete_many({})

# 3. Перевизначення залежностей (Dependency Override)
@pytest_asyncio.fixture(scope="function")
async def client():
    # Використовуємо ASGITransport для тестування FastAPI
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

# 4. Створення тестового адміна
@pytest_asyncio.fixture(scope="function")
async def admin_token(client):
    admin_data = {
        "username": "superadmin",
        "password": "admin123",
        "role": "admin",
        "nickname": "Admin",
        "first_name": "Test",
        "last_name": "Admin"
    }
    await client.post("/register", json=admin_data)
    
    response = await client.post("/login", json={
        "username": "superadmin", 
        "password": "admin123"
    })
    return response.json()["token"]

# 5. Створення тестового юзера
@pytest_asyncio.fixture(scope="function")
async def user_token(client):
    user_data = {
        "username": "simpleuser",
        "password": "user123",
        "role": "user",
        "nickname": "User",
        "first_name": "Test",
        "last_name": "User"
    }
    await client.post("/register", json=user_data)
    
    response = await client.post("/login", json={
        "username": "simpleuser", 
        "password": "user123"
    })
    return response.json()["token"]