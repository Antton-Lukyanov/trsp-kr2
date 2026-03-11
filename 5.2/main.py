from fastapi import FastAPI, HTTPException, Response, Cookie
from pydantic import BaseModel
import hashlib
import hmac
from typing import Optional

app = FastAPI()

# Секретный ключ для подписи
SECRET_KEY = "my-super-secret-key-change-in-production".encode()

USERS_DB = {
    "user123": "password123",
}

def create_signature(data: str) -> str:
    """Создает HMAC-SHA256 подпись для строки данных."""
    return hmac.new(SECRET_KEY, data.encode(), hashlib.sha256).hexdigest()

def verify_signature(data: str, signature: str) -> bool:
    """Проверяет подпись."""
    expected_signature = create_signature(data)
    return hmac.compare_digest(expected_signature, signature)

class LoginData(BaseModel):
    username: str
    password: str

@app.post("/login")
async def login(response: Response, login_data: LoginData):
    """Аутентификация и установка подписанной куки."""
    if USERS_DB.get(login_data.username) != login_data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Используем username как user_id (для простоты)
    user_id = login_data.username

    # Создаем подпись
    signature = create_signature(user_id)

    # Формируем значение куки: user_id.signature
    session_token = f"{user_id}.{signature}"

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=300,  # 5 минут
    )
    return {"message": "Login successful"}

@app.get("/profile")
async def get_profile(session_token: Optional[str] = Cookie(None)):
    """Защищенный маршрут, проверяющий подпись."""
    if not session_token:
        raise HTTPException(status_code=401, detail="Unauthorized")

    # Разбираем куку на части
    parts = session_token.split('.')
    if len(parts) != 2:
        raise HTTPException(status_code=401, detail="Invalid session format")

    user_id, signature = parts

    # Проверяем подпись
    if not verify_signature(user_id, signature):
        raise HTTPException(status_code=401, detail="Invalid signature")

    # Подпись верна, возвращаем данные профиля
    return {"user_id": user_id, "profile": f"Profile data for {user_id}"}