from fastapi import FastAPI, HTTPException, Response, Cookie
from pydantic import BaseModel
import uuid
import hashlib
import hmac
import time
from typing import Optional

app = FastAPI()

SECRET_KEY = "my-super-secret-key-change-in-production".encode()

# Время жизни сессии в секундах
SESSION_DURATION = 300  # 5 минут
# Порог для продления сессии (в секундах)
RENEWAL_THRESHOLD = 180  # 3 минуты

USERS_DB = {
    "user123": "password123",
}

def create_signature(data: str) -> str:
    """Создает HMAC-SHA256 подпись."""
    return hmac.new(SECRET_KEY, data.encode(), hashlib.sha256).hexdigest()

def verify_signature(data: str, signature: str) -> bool:
    """Проверяет подпись."""
    expected = create_signature(data)
    return hmac.compare_digest(expected, signature)

def create_session_token(user_id: str, timestamp: int) -> str:
    """Создает полное значение куки: user_id.timestamp.signature."""
    data = f"{user_id}.{timestamp}"
    signature = create_signature(data)
    return f"{data}.{signature}"

def parse_session_token(token: str):
    """Разбирает куку на части."""
    parts = token.split('.')
    if len(parts) != 3:
        return None, None, None
    user_id, timestamp_str, signature = parts
    try:
        timestamp = int(timestamp_str)
    except ValueError:
        return None, None, None
    return user_id, timestamp, signature

class LoginData(BaseModel):
    username: str
    password: str

@app.post("/login")
async def login(response: Response, login_data: LoginData):
    """Устанавливает сессионную куку с временем последней активности."""
    if USERS_DB.get(login_data.username) != login_data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Генерируем UUID для user_id
    user_id = str(uuid.uuid4())
    current_time = int(time.time())

    session_token = create_session_token(user_id, current_time)

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=SESSION_DURATION,
    )
    return {"message": f"Login successful for user {login_data.username} (UUID: {user_id})"}

@app.get("/profile")
async def get_profile(response: Response, session_token: Optional[str] = Cookie(None)):
    """Защищенный маршрут с проверкой и продлением сессии."""
    if not session_token:
        raise HTTPException(status_code=401, detail="Session expired")

    # 1. Разбор и проверка целостности
    user_id, token_timestamp, signature = parse_session_token(session_token)
    if not all([user_id, token_timestamp, signature]):
        raise HTTPException(status_code=401, detail="Invalid session")

    data_to_verify = f"{user_id}.{token_timestamp}"
    if not verify_signature(data_to_verify, signature):
        raise HTTPException(status_code=401, detail="Invalid session signature")

    # 2. Проверка времени
    current_time = int(time.time())
    time_elapsed = current_time - token_timestamp

    if time_elapsed > SESSION_DURATION:
        raise HTTPException(status_code=401, detail="Session expired")

    # 3. Решение о продлении
    if time_elapsed >= RENEWAL_THRESHOLD:
        # Продлеваем сессию
        new_timestamp = current_time
        new_session_token = create_session_token(user_id, new_timestamp)
        response.set_cookie(
            key="session_token",
            value=new_session_token,
            httponly=True,
            max_age=SESSION_DURATION,
        )

    # Возвращаем данные профиля
    return {
        "user_id": user_id,
        "message": "Profile data",
        "time_elapsed": time_elapsed,
        "renewed": time_elapsed >= RENEWAL_THRESHOLD
    }