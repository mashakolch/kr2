# задание 5.4 - 5.5

from fastapi import FastAPI, Request, HTTPException, status, Depends
from pydantic import BaseModel, Field, validator
from datetime import datetime
import re
import uvicorn

app = FastAPI()

class CommonHeaders(BaseModel):
    user_agent: str = Field(..., alias="User-Agent")
    accept_language: str = Field(..., alias="Accept-Language")
    
    @validator('accept_language')
    def validate_accept_language(cls, v):
        pattern = r'^([a-z]{2}-[A-Z]{2}(;q=[01](\.\d{1,3})?)?,?)*$|^([a-z]{2}(;q=[01](\.\d{1,3})?)?,?)*$'
        if not re.match(pattern, v) and v != "*":
            raise ValueError('Invalid Accept-Language format')
        return v
    
    class Config:
        allow_population_by_field_name = True

async def get_common_headers(request: Request) -> CommonHeaders:
    try:
        return CommonHeaders(
            user_agent=request.headers.get("User-Agent"),
            accept_language=request.headers.get("Accept-Language")
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@app.get("/headers")
def get_headers(headers: CommonHeaders = Depends(get_common_headers)):
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }

@app.get("/info")
def get_info(headers: CommonHeaders = Depends(get_common_headers)):
    current_time = datetime.now().isoformat()
    
    response = {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }
    
    return response

