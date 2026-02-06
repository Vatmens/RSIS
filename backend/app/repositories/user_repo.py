from typing import List, Optional
from bson import ObjectId
from app.database import users_collection
from app.domain.models import User

class MongoUserRepository:
    async def get_all(self) -> List[User]:
        users = []
        cursor = users_collection.find({})
        async for doc in cursor:
            users.append(User(**doc))
        return users

    async def get_by_username(self, username: str) -> Optional[User]:
        doc = await users_collection.find_one({"username": username})
        return User(**doc) if doc else None

    async def get_by_id(self, user_id: str) -> Optional[User]:
        if not ObjectId.is_valid(user_id):
            return None
        doc = await users_collection.find_one({"_id": ObjectId(user_id)})
        return User(**doc) if doc else None

    async def create(self, user: User) -> User:
        user_dict = user.model_dump(by_alias=True, exclude={"id"})
        result = await users_collection.insert_one(user_dict)
        user.id = str(result.inserted_id)
        return user

    async def update(self, user_id: str, update_data: dict) -> bool:
        if not ObjectId.is_valid(user_id):
            return False
        result = await users_collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data}
        )
        return result.modified_count > 0

    async def delete(self, user_id: str) -> bool:
        if not ObjectId.is_valid(user_id):
            return False
        result = await users_collection.delete_one({"_id": ObjectId(user_id)})
        return result.deleted_count > 0