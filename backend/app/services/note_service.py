from app.domain.models import Note, NoteCreate, NoteUpdate
from app.repositories.note_repo import MongoNoteRepository

class NoteService:
    def __init__(self, repo: MongoNoteRepository):
        self.repo = repo

    async def create_note(self, user_id: str, data: NoteCreate) -> Note:
        # Створюємо об'єкт Note. ID буде None, Mongo його створить
        new_note = Note(
            user_id=user_id,
            title=data.title,
            content=data.content
        )
        return await self.repo.create(new_note)  # <--- await

    async def get_user_notes(self, user_id: str):
        return await self.repo.get_all_by_user(user_id) # <--- await

    async def get_note(self, note_id: str, user_id: str):
        note = await self.repo.get_by_id(note_id) # <--- await
        if not note:
            return None
        if note.user_id != user_id:
            raise ValueError("Access denied")
        return note

    async def update_note(self, user_id: str, note_id: str, data: NoteUpdate):
        # Спочатку перевіряємо, чи існує нотатка і чи вона наша
        current_note = await self.get_note(note_id, user_id) # <--- await
        if not current_note:
            raise ValueError("Note not found or access denied")
        
        # Формуємо словник для оновлення (тільки те, що змінилося)
        update_data = data.model_dump(exclude_unset=True)
        
        return await self.repo.update(note_id, update_data) # <--- await

    async def delete_note(self, user_id: str, note_id: str):
        current_note = await self.get_note(note_id, user_id) # <--- await
        if not current_note:
            raise ValueError("Note not found or access denied")
            
        return await self.repo.delete(note_id) # <--- await