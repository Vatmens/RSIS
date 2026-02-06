from typing import List
from datetime import datetime
from app.repositories.note_repo import SqlNoteRepository
from app.domain.entities import NoteEntity
from app.domain.models import NoteCreate, NoteUpdate

class NoteService:
    def __init__(self, repo: SqlNoteRepository):
        self.repo = repo

    def get_user_notes(self, user_id: int):
        notes = self.repo.get_all_by_user(user_id)
        # Сортування можна робити тут або в SQL (order_by)
        return sorted(notes, key=lambda n: n.created_at, reverse=True)

    def create_note(self, user_id: int, data: NoteCreate):
        if not data.title or not data.title.strip():
            raise ValueError("Note title is required")

        new_note = NoteEntity(
            user_id=user_id,
            title=data.title,
            content=data.content,
            created_at=datetime.now(),
            updated_at=None
        )
        return self.repo.create(new_note)

    def update_note(self, user_id: int, note_id: int, data: NoteUpdate):
        note = self.repo.get_by_id(note_id)
        
        if not note or note.user_id != user_id:
            raise ValueError("Note not found")
        
        if not data.title or not data.title.strip():
            raise ValueError("Note title is required")

        note.title = data.title
        note.content = data.content
        note.updated_at = datetime.now()
        
        return self.repo.update(note)

    def delete_note(self, user_id: int, note_id: int):
        note = self.repo.get_by_id(note_id)
        if not note or note.user_id != user_id:
            raise ValueError("Note not found")
            
        self.repo.delete(note)