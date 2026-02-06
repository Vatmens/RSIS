import uvicorn
from fastapi import FastAPI, Depends, HTTPException, status, Body
from fastapi.middleware.cors import CORSMiddleware
from typing import List

# --- Imports from your app ---
from app.database import check_db_connection
from app.domain.models import (
    User, UserCreate, UserLogin, AuthResponse, 
    Note, NoteCreate, NoteUpdate, 
    UserUpdateAdmin, UserRole, UserProfileUpdate
)
# Repositories
from app.repositories.user_repo import MongoUserRepository
from app.repositories.note_repo import MongoNoteRepository

# Services
from app.services.auth_service import AuthService, get_current_user
from app.services.note_service import NoteService
from app.services.admin_service import AdminService

# --- App Setup ---
app = FastAPI()

# CORS Configuration (для React)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"], # React порти
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Startup Event ---
@app.on_event("startup")
async def startup_db_client():
    await check_db_connection()

# --- Dependency Injection Factories ---

def get_user_repo():
    return MongoUserRepository()

def get_note_repo():
    return MongoNoteRepository()

def get_auth_service(repo: MongoUserRepository = Depends(get_user_repo)):
    return AuthService(repo)

def get_note_service(repo: MongoNoteRepository = Depends(get_note_repo)):
    return NoteService(repo)

def get_admin_service(repo: MongoUserRepository = Depends(get_user_repo)):
    return AdminService(repo)

# --- Security Dependency for Admin ---
async def get_current_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != UserRole.admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Not enough permissions (Admin only)"
        )
    return user

# ==========================================
# ROUTES: AUTHENTICATION
# ==========================================

@app.post("/register", response_model=User)
async def register(
    user_data: UserCreate, 
    service: AuthService = Depends(get_auth_service)
):
    return await service.register_user(user_data)

@app.post("/login", response_model=AuthResponse)
async def login(
    data: UserLogin, 
    service: AuthService = Depends(get_auth_service)
):
    return await service.authenticate_user(data)

# ==========================================
# ROUTES: PROFILE
# ==========================================

@app.get("/profile/me", response_model=User)
async def get_my_profile(current_user: User = Depends(get_current_user)):
    return current_user

@app.put("/profile/me", response_model=User)
async def update_my_profile(
    data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    user_repo: MongoUserRepository = Depends(get_user_repo)
):
    # Оскільки профіль простий, оновимо через репо тут
    update_data = data.model_dump(exclude_unset=True)
    if not update_data:
        return current_user
        
    await user_repo.update(current_user.id, update_data)
    # Повертаємо оновленого юзера
    updated_user = await user_repo.get_by_id(current_user.id)
    return updated_user

# ==========================================
# ROUTES: NOTES
# ==========================================

@app.get("/notes", response_model=List[Note])
async def get_notes(
    current_user: User = Depends(get_current_user),
    service: NoteService = Depends(get_note_service)
):
    # Передаємо ID як рядок
    return await service.get_user_notes(str(current_user.id))

@app.post("/notes", response_model=Note)
async def create_note(
    note: NoteCreate,
    current_user: User = Depends(get_current_user),
    service: NoteService = Depends(get_note_service)
):
    return await service.create_note(str(current_user.id), note)

@app.get("/notes/{note_id}", response_model=Note)
async def get_note(
    note_id: str,
    current_user: User = Depends(get_current_user),
    service: NoteService = Depends(get_note_service)
):
    note = await service.get_note(note_id, str(current_user.id))
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note

@app.put("/notes/{note_id}", response_model=Note)
async def update_note(
    note_id: str,
    data: NoteUpdate,
    current_user: User = Depends(get_current_user),
    service: NoteService = Depends(get_note_service)
):
    try:
        updated_note = await service.update_note(str(current_user.id), note_id, data)
        if not updated_note:
             raise HTTPException(status_code=404, detail="Note not found")
        return updated_note
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))

@app.delete("/notes/{note_id}")
async def delete_note(
    note_id: str,
    current_user: User = Depends(get_current_user),
    service: NoteService = Depends(get_note_service)
):
    try:
        success = await service.delete_note(str(current_user.id), note_id)
        if not success:
             raise HTTPException(status_code=404, detail="Note not found")
        return {"message": "Note deleted"}
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))

# ==========================================
# ROUTES: ADMIN PANEL (Lab 4)
# ==========================================

@app.get("/admin/users", response_model=List[User])
async def admin_get_all_users(
    admin: User = Depends(get_current_admin),
    service: AdminService = Depends(get_admin_service)
):
    return await service.get_all_users()

@app.post("/admin/users", response_model=User)
async def admin_create_user(
    user_data: UserCreate,
    admin: User = Depends(get_current_admin),
    service: AdminService = Depends(get_admin_service)
):
    try:
        return await service.create_user(user_data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.put("/admin/users/{user_id}")
async def admin_update_user(
    user_id: str,
    data: UserUpdateAdmin,
    admin: User = Depends(get_current_admin),
    service: AdminService = Depends(get_admin_service)
):
    try:
        await service.update_user(user_id, data)
        return {"message": "User updated"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/admin/users/{user_id}")
async def admin_delete_user(
    user_id: str,
    admin: User = Depends(get_current_admin),
    service: AdminService = Depends(get_admin_service)
):
    try:
        await service.delete_user(user_id, str(admin.id))
        return {"message": "User deleted"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == "__main__":
    # Цей блок важливий для Windows (Process Spawn Error)
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)