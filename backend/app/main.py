import logging  # <--- ОСЬ ЦЬОГО РЯДКА НЕ ВИСТАЧАЛО
import os
from datetime import date
from typing import List

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

# --- ІМПОРТИ БАЗИ ДАНИХ ---
from app.database import engine, Base, get_db
# Імпортуємо сутності, щоб SQLAlchemy знала про них і створила таблиці
from app.domain.entities import UserEntity, NoteEntity 

# --- ІМПОРТИ РЕПОЗИТОРІЇВ (SQL) ---
from app.repositories.user_repo import SqlUserRepository
from app.repositories.note_repo import SqlNoteRepository

# --- ІМПОРТИ МОДЕЛЕЙ ТА СЕРВІСІВ ---
from app.domain.models import (
    UserLogin, AuthResponse, User, UserProfileUpdate, UserStatus,
    Note, NoteCreate, NoteUpdate
)
from app.services.auth_service import AuthService
from app.services.note_service import NoteService

# --- СТВОРЕННЯ ТАБЛИЦЬ ПРИ ЗАПУСКУ ---
# Ця команда створює файл sql_app.db і таблиці, якщо їх немає
Base.metadata.create_all(bind=engine)

# Налаштування логування
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# --- CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- STATIC FILES ---
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# --- DEPENDENCY INJECTION (ЗВ'ЯЗОК З БД) ---

def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    # Використовуємо SQL репозиторій
    repo = SqlUserRepository(db)
    
    # Створюємо тестового юзера (admin), якщо база порожня
    # Це зручно для тестування, щоб не реєструватися вручну
    if not repo.get_user_by_username("testuser"):
        test_user = User(
            id=0, # ID база видасть сама
            username="testuser",
            password_hash="fakehash", 
            nickname="Tester",
            first_name="Test",
            last_name="User",
            date_of_birth=date(2000, 1, 1),
            sex=True,
            status=UserStatus.student,
            photo_path=""
        )
        repo.create_user(test_user)
        logger.info("Created default test user: testuser")
    
    return AuthService(repo)

def get_note_service(db: Session = Depends(get_db)) -> NoteService:
    repo = SqlNoteRepository(db)
    return NoteService(repo)

# --- ENDPOINTS: AUTH & PROFILE ---

@app.post("/login", response_model=AuthResponse)
def login(credentials: UserLogin, service: AuthService = Depends(get_auth_service)):
    try:
        return service.authenticate(credentials)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))

@app.get("/profile/{user_id}", response_model=User)
def get_profile(user_id: int, service: AuthService = Depends(get_auth_service)):
    try:
        return service.get_profile(user_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.put("/profile/{user_id}", response_model=User)
def update_profile(user_id: int, data: UserProfileUpdate, service: AuthService = Depends(get_auth_service)):
    try:
        return service.update_profile(user_id, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/profile/{user_id}/avatar")
async def upload_avatar(user_id: int, file: UploadFile = File(...), service: AuthService = Depends(get_auth_service)):
    try:
        updated_user = await service.update_avatar(user_id, file)
        return {"info": "File saved", "path": updated_user.photo_path}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error saving avatar: {e}")
        raise HTTPException(status_code=500, detail="Failed to save profile")

# --- ENDPOINTS: NOTES (CRUD) ---

@app.get("/notes", response_model=List[Note])
def get_notes(
    user_id: int, 
    service: NoteService = Depends(get_note_service)
):
    return service.get_user_notes(user_id)

@app.post("/notes", response_model=Note)
def create_note(
    user_id: int, 
    note: NoteCreate, 
    service: NoteService = Depends(get_note_service)
):
    try:
        return service.create_note(user_id, note)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/notes/{note_id}", response_model=Note)
def update_note(
    user_id: int, 
    note_id: int, 
    note: NoteUpdate, 
    service: NoteService = Depends(get_note_service)
):
    try:
        return service.update_note(user_id, note_id, note)
    except ValueError as e:
        status_code = 404 if "not found" in str(e) else 400
        raise HTTPException(status_code=status_code, detail=str(e))

@app.delete("/notes/{note_id}")
def delete_note(
    user_id: int, 
    note_id: int, 
    service: NoteService = Depends(get_note_service)
):
    try:
        service.delete_note(user_id, note_id)
        return {"message": "Note successfully deleted"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)