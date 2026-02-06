from typing import List, Optional
from sqlalchemy.orm import Session
from app.domain.entities import NoteEntity
from app.domain.models import Note as NoteModel

# --- SQL РЕАЛІЗАЦІЯ ---
class SqlNoteRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all_by_user(self, user_id: int) -> List[NoteEntity]:
        return self.db.query(NoteEntity).filter(NoteEntity.user_id == user_id).all()

    def get_by_id(self, note_id: int) -> NoteEntity:
        return self.db.query(NoteEntity).filter(NoteEntity.id == note_id).first()

    def create(self, note_entity: NoteEntity) -> NoteEntity:
        self.db.add(note_entity)
        self.db.commit()
        self.db.refresh(note_entity)
        return note_entity

    def update(self, note_entity: NoteEntity) -> NoteEntity:
        self.db.commit()
        self.db.refresh(note_entity)
        return note_entity

    def delete(self, note_entity: NoteEntity):
        self.db.delete(note_entity)
        self.db.commit()

# --- IN-MEMORY РЕАЛІЗАЦІЯ (ДЛЯ ТЕСТІВ) ---
class InMemoryNoteRepository:
    def __init__(self):
        self.notes = {}
        self.next_id = 1

    def get_all_by_user(self, user_id: int) -> List[NoteModel]:
        return [n for n in self.notes.values() if n.user_id == user_id]

    def get_by_id(self, note_id: int) -> Optional[NoteModel]:
        return self.notes.get(note_id)

    def create(self, note: NoteModel) -> NoteModel:
        # Симуляція автоінкременту та збереження
        if note.id == 0:
            note.id = self.next_id
            self.next_id += 1
        self.notes[note.id] = note
        return note

    def update(self, note: NoteModel) -> NoteModel:
        self.notes[note.id] = note
        return note

    def delete(self, note):
        # Приймаємо об'єкт, видаляємо за ID
        if isinstance(note, NoteModel):
             if note.id in self.notes:
                del self.notes[note.id]
        elif isinstance(note, int): # Якщо передали ID
             if note in self.notes:
                del self.notes[note]