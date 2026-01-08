from pydantic import BaseModel

class User(BaseModel):
    id: int
    username: str
    password_hash: str  # У реальності тут має бути хеш, для лаби - просто пароль
    full_name: str

class UserLogin(BaseModel):
    username: str
    password: str

class AuthResponse(BaseModel):
    token: str
    message: str