# ... (імпорти ті самі) ...
import logging
import os
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi import Header, status

from app.domain.models import UserLogin, AuthResponse, User, UserProfileUpdate
from app.repositories.user_repo import InMemoryUserRepository, IUserRepository
from app.services.auth_service import AuthService

logging.basicConfig(level=logging.INFO)
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Підключаємо папку uploads як статику, щоб фото були доступні за URL
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

user_repo_instance = InMemoryUserRepository()

def get_user_repo() -> IUserRepository:
    return user_repo_instance

def get_auth_service(repo: IUserRepository = Depends(get_user_repo)) -> AuthService:
    return AuthService(repo)

def get_auth_service(repo: IUserRepository = Depends(get_user_repo)) -> AuthService:
    return AuthService(repo)

# ... (login залишається без змін) ...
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
        # Обробка помилок валідації (4а)
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/profile/{user_id}/avatar")
async def upload_avatar(user_id: int, file: UploadFile = File(...), service: AuthService = Depends(get_auth_service)):
    try:
        updated_user = await service.update_avatar(user_id, file)
        return {"info": "File saved", "path": updated_user.photo_path}
    except ValueError as e:
        # Обробка помилок фото (5а, 5б)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Обробка помилки сервера (7а)
        logging.error(f"Error saving avatar: {e}")
        raise HTTPException(status_code=500, detail="Failed to save profile")



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)