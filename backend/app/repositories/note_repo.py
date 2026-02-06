from typing import List, Optional
from bson import ObjectId
from datetime import datetime
from app.database import notes_collection
from app.domain.models import Note

class MongoNoteRepository:
    """
    Репозиторій для роботи з нотатками через MongoDB (Motor)
    """

    async def create(self, note: Note) -> Note:
        # 1. Конвертуємо Pydantic модель у словник
        # exclude={"id"} важливо, щоб Mongo сам згенерував _id
        note_dict = note.model_dump(by_alias=True, exclude={"id"})
        
        # 2. Вставляємо в базу
        result = await notes_collection.insert_one(note_dict)
        
        # 3. Присвоюємо згенерований ID назад у модель
        note.id = str(result.inserted_id)
        return note

    async def get_all_by_user(self, user_id: str) -> List[Note]:
        notes = []
        # Шукаємо всі записи, де user_id збігається
        cursor = notes_collection.find({"user_id": user_id})
        
        # Асинхронно перебираємо курсор
        async for document in cursor:
            # Конвертуємо BSON документ назад у Pydantic модель
            notes.append(Note(**document))
            
        return notes

    async def get_by_id(self, note_id: str) -> Optional[Note]:
        # Перевірка на валідність ObjectId, щоб уникнути помилок драйвера
        if not ObjectId.is_valid(note_id):
            return None
            
        document = await notes_collection.find_one({"_id": ObjectId(note_id)})
        
        if document:
            return Note(**document)
        return None

    async def update(self, note_id: str, update_data: dict) -> Optional[Note]:
        if not ObjectId.is_valid(note_id):
            return None

        # Оновлюємо поле updated_at автоматично
        update_data["updated_at"] = datetime.utcnow()

        # Виконуємо update
        result = await notes_collection.update_one(
            {"_id": ObjectId(note_id)},
            {"$set": update_data}
        )

        if result.modified_count > 0:
            # Якщо оновлення успішне, повертаємо оновлений об'єкт
            return await self.get_by_id(note_id)
        
        # Якщо нічого не змінилось (або ID не знайдено)
        return await self.get_by_id(note_id)

    async def delete(self, note_id: str) -> bool:
        if not ObjectId.is_valid(note_id):
            return False
            
        result = await notes_collection.delete_one({"_id": ObjectId(note_id)})
        return result.deleted_count > 0