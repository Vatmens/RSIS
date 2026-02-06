from app.repositories.user_repo import MongoUserRepository
from app.domain.models import UserCreate, UserUpdateAdmin, User, UserRole
from app.utils.security import get_password_hash

class AdminService:
    def __init__(self, user_repo: MongoUserRepository):
        self.repo = user_repo

    async def get_all_users(self):
        return await self.repo.get_all()

    async def create_user(self, data: UserCreate):
        existing = await self.repo.get_by_username(data.username)
        if existing:
            raise ValueError("Username already taken")
        
        new_user = User(
            username=data.username,
            password_hash=get_password_hash(data.password),
            role=data.role,
            nickname=data.nickname,
            first_name=data.first_name,
            last_name=data.last_name
        )
        return await self.repo.create(new_user)

    async def update_user(self, user_id: str, data: UserUpdateAdmin):
        # Логіка оновлення (можна додати перевірку на унікальність email/username)
        update_dict = data.model_dump(exclude_unset=True)
        if not update_dict:
            return
        await self.repo.update(user_id, update_dict)

    async def delete_user(self, user_id: str, current_admin_id: str):
        if user_id == current_admin_id:
            raise ValueError("Cannot delete yourself")
        await self.repo.delete(user_id)
        
    async def toggle_block_status(self, user_id: str, is_active: bool, current_admin_id: str):
        if user_id == current_admin_id:
             raise ValueError("Cannot block yourself")
        await self.repo.update(user_id, {"is_active": is_active})