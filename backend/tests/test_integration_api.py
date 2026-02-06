import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_register_and_login(client: AsyncClient):
    # 1. Register
    response = await client.post("/register", json={
        "username": "newuser",
        "password": "securepass",
        "nickname": "Tester"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "newuser"
    assert "_id" in data # Mongo ID

    # 2. Login
    login_res = await client.post("/login", json={
        "username": "newuser",
        "password": "securepass"
    })
    assert login_res.status_code == 200
    token = login_res.json()["token"]
    assert token is not None

@pytest.mark.asyncio
async def test_admin_can_get_users(client: AsyncClient, admin_token):
    response = await client.get("/admin/users", headers={
        "Authorization": f"Bearer {admin_token}"
    })
    assert response.status_code == 200
    users = response.json()
    assert isinstance(users, list)
    assert len(users) >= 1 # Як мінімум сам адмін там є

@pytest.mark.asyncio
async def test_user_cannot_access_admin_panel(client: AsyncClient, user_token):
    response = await client.get("/admin/users", headers={
        "Authorization": f"Bearer {user_token}"
    })
    # Очікуємо 403 Forbidden
    assert response.status_code == 403

@pytest.mark.asyncio
async def test_admin_can_block_user(client: AsyncClient, admin_token):
    # 1. Створюємо юзера (через адмінку або реєстрацію)
    user_payload = {
        "username": "tobe_blocked",
        "password": "123",
        "role": "user"
    }
    create_res = await client.post("/admin/users", json=user_payload, headers={
        "Authorization": f"Bearer {admin_token}"
    })
    user_id = create_res.json()["_id"]

    # 2. Блокуємо юзера (оновлюємо is_active = False)
    block_res = await client.put(f"/admin/users/{user_id}", json={
        "is_active": False
    }, headers={
        "Authorization": f"Bearer {admin_token}"
    })
    assert block_res.status_code == 200

    # 3. Перевіряємо, чи заблокований юзер може увійти
    login_res = await client.post("/login", json={
        "username": "tobe_blocked",
        "password": "123"
    })
    assert login_res.status_code == 400 # User is blocked
    assert "blocked" in login_res.json()["detail"]

@pytest.mark.asyncio
async def test_crud_notes(client: AsyncClient, user_token):
    headers = {"Authorization": f"Bearer {user_token}"}

    # 1. Create Note
    note_data = {"title": "Test Note", "content": "Content"}
    res = await client.post("/notes", json=note_data, headers=headers)
    assert res.status_code == 200
    note_id = res.json()["_id"]

    # 2. Get Notes
    res = await client.get("/notes", headers=headers)
    assert len(res.json()) == 1
    assert res.json()[0]["title"] == "Test Note"

    # 3. Update Note
    res = await client.put(f"/notes/{note_id}", json={"title": "Updated Title"}, headers=headers)
    assert res.status_code == 200
    assert res.json()["title"] == "Updated Title"

    # 4. Delete Note
    res = await client.delete(f"/notes/{note_id}", headers=headers)
    assert res.status_code == 200

    # 5. Verify Deletion
    res = await client.get(f"/notes/{note_id}", headers=headers)
    assert res.status_code == 404