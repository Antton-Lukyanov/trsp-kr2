from fastapi import FastAPI
from pydantic import BaseModel, EmailStr, Field
from typing import Optional

app = FastAPI()

class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Имя пользователя, обязательно")
    email: EmailStr = Field(..., description="Email пользователя, должен быть валидным")
    age: Optional[int] = Field(None, gt=0, description="Возраст, положительное число, опционально")
    is_subscribed: Optional[bool] = Field(False, description="Флаг подписки, опционально")

@app.post("/create_user")
async def create_user(user: UserCreate):
    """
    Принимает данные пользователя, валидирует их и возвращает обратно.
    """
    return user