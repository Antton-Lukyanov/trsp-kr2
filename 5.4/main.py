from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
import re

app = FastAPI()

class CommonHeaders(BaseModel):
    """
    Модель для валидации заголовков.
    """
    user_agent: str = Field(..., alias="user-agent")
    accept_language: str = Field(..., alias="accept-language")

    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, v: str) -> str:
        """
        Проверка формата Accept-Language.
        """
        if not v or not re.match(r"^[a-zA-Z0-9,\-;\.\*=q ]+$", v):
            raise ValueError("Invalid format for Accept-Language header")
        return v

@app.get("/headers")
async def get_headers(headers: CommonHeaders = Header()):
    """
    Возвращает заголовки User-Agent и Accept-Language.
    """
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language,
    }

@app.get("/info")
async def get_info(response: Response, headers: CommonHeaders = Header()):
    """
    Возвращает приветствие и заголовки, устанавливает заголовок X-Server-Time.
    """
    # Устанавливаем кастомный заголовок ответа
    response.headers["X-Server-Time"] = datetime.now().isoformat()

    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language,
        },
    }