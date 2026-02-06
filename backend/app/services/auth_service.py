from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from datetime import timedelta

# Імпортуємо моделі та репозиторій
from app.domain.models import User, UserCreate, UserLogin, AuthResponse
from app.repositories.user_repo import MongoUserRepository 

# !!! ІМПОРТУЄМО УТИЛІТИ БЕЗПЕКИ !!!
from app.utils.security import (
    verify_password, 
    get_password_hash, 
    create_access_token, 
    SECRET_KEY, 
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

class AuthService:
    def __init__(self, user_repo: MongoUserRepository):
        self.user_repo = user_repo

    async def register_user(self, user_data: UserCreate) -> User:
        # Перевіряємо, чи існує користувач
        existing_user = await self.user_repo.get_by_username(user_data.username)
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already registered")
        
        # Хешуємо пароль через утиліту
        hashed_password = get_password_hash(user_data.password)
        
        new_user = User(
            username=user_data.username,
            password_hash=hashed_password,
            role=user_data.role,
            nickname=user_data.nickname,
            first_name=user_data.first_name,
            last_name=user_data.last_name
        )
        
        return await self.user_repo.create(new_user)

    async def authenticate_user(self, data: UserLogin) -> AuthResponse:
        user = await self.user_repo.get_by_username(data.username)
        
        # Перевіряємо пароль через утиліту
        if not user or not verify_password(data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
            
        if not user.is_active:
             raise HTTPException(status_code=400, detail="User is blocked")

        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        # Створюємо токен через утиліту
        access_token = create_access_token(
            data={"sub": user.username, "role": user.role.value},
            expires_delta=access_token_expires
        )
        
        return AuthResponse(
            token=access_token, 
            message="Login successful"
        )

# --- DEPENDENCY INJECTION ---

async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    repo = MongoUserRepository()
    user = await repo.get_by_username(username)
    
    if user is None:
        raise credentials_exception
    return user