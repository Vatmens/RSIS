import logging
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.domain.models import UserLogin, AuthResponse
from app.repositories.user_repo import InMemoryUserRepository, IUserRepository
from app.services.auth_service import AuthService

# Налаштування логування
logging.basicConfig(level=logging.INFO)

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# --- ПОЧАТОК ЗМІН ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Дозволяє будь-яке джерело (localhost, 127.0.0.1 і т.д.)
    allow_credentials=True,
    allow_methods=["*"],  # Дозволяє всі методи (GET, POST, OPTIONS...)
    allow_headers=["*"],  # Дозволяє всі заголовки
)

# Dependency Injection Container
def get_user_repo() -> IUserRepository:
    return InMemoryUserRepository()

def get_auth_service(repo: IUserRepository = Depends(get_user_repo)) -> AuthService:
    return AuthService(repo)

@app.post("/login", response_model=AuthResponse)
def login(credentials: UserLogin, service: AuthService = Depends(get_auth_service)):
    try:
        return service.authenticate(credentials)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)