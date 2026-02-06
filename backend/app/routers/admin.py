from fastapi import APIRouter, Depends, HTTPException
from typing import List
from app.main import get_current_admin # Імпортуємо залежність
from app.services.admin_service import AdminService
from app.repositories.user_repo import MongoUserRepository
from app.domain.models import User, UserCreate, UserUpdateAdmin

router = APIRouter(prefix="/admin", tags=["Admin"])

# Dependency Injection для сервісу
def get_admin_service():
    return AdminService(MongoUserRepository())

@router.get("/users", response_model=List[User])
async def get_all_users(
    admin: User = Depends(get_current_admin),
    service: AdminService = Depends(get_admin_service)
):
    return await service.get_all_users()

@router.post("/users")
async def create_user(
    user_data: UserCreate,
    admin: User = Depends(get_current_admin),
    service: AdminService = Depends(get_admin_service)
):
    try:
        return await service.create_user(user_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.put("/users/{user_id}")
async def update_user(
    user_id: str,
    data: UserUpdateAdmin,
    admin: User = Depends(get_current_admin),
    service: AdminService = Depends(get_admin_service)
):
    await service.update_user(user_id, data)
    return {"message": "Updated"}

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    admin: User = Depends(get_current_admin),
    service: AdminService = Depends(get_admin_service)
):
    try:
        await service.delete_user(user_id, str(admin.id))
        return {"message": "Deleted"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))