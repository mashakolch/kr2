# задание 3.1
from fastapi import FastAPI
from pydantic import BaseModel, Field, EmailStr
from typing import  Optional

class UserCreate(BaseModel):
    name: str= Field(..., min_length=1)
    email: EmailStr = Field(..., description="email")
    age: Optional[int] = Field(None, gt =0) 
    is_subscribed: bool = Field(False)

fake_db = []
app = FastAPI()

@app.post('/create_user', response_model = UserCreate)
async def income_data(user_create: UserCreate):
    fake_db.append({"name": user_create.name, "email": user_create.email, "age": user_create.age, "is_subscribed": user_create.is_subscribed})
    return user_create