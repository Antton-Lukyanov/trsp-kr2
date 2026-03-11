from fastapi import FastAPI, HTTPException, Response, Cookie
from pydantic import BaseModel
import uuid
from typing import Optional

app = FastAPI()

# Простая "база данных" пользователей (для примера)
USERS_DB = {
    "user123": "password123",
    "alice": "alicepass",
}

# Хранилище сессий
SESSION_STORE = {}

class LoginData(BaseModel):
    username: str
    password: str

@app.post("/login")
async def login(response: Response, login_data: LoginData):
    """
    Проверяет логин/пароль и устанавливает сессионную куку.
    """
    # Проверка учетных данных
    stored_password = USERS_DB.get(login_data.username)
    if not stored_password or stored_password != login_data.password:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    # Генерация уникального токена сессии
    session_token = str(uuid.uuid4())

    # Сохраняем сессию
    SESSION_STORE[session_token] = login_data.username

    # Устанавливаем куку
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=1800,   # 30 минут
    )
    return {"message": "Login successful"}

@app.get("/user")
async def get_user(session_token: Optional[str] = Cookie(None)):
    """
    Защищенный маршрут, требующий валидной сессионной куки.
    """
    if not session_token or session_token not in SESSION_STORE:
        raise HTTPException(status_code=401, detail="Unauthorized")

    username = SESSION_STORE[session_token]
    return {"username": username, "message": "User profile data"}