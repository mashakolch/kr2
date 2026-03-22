# задания 5.1 - 5.3

from fastapi import FastAPI, Request, Response, HTTPException, Depends
from pydantic import BaseModel
import uuid
import time
import hmac
import hashlib
import base64
from typing import Optional
import uvicorn

app = FastAPI()

SECRET_KEY = b"your-secret-key-here-change-in-production-12345!@#$"

USERS_DB = {
    "user123": {
        "user_id": "550e8400-e29b-41d4-a716-446655440000",
        "password": "password123",
        "email": "user123@example.com",
        "full_name": "John Doe"
    },
    "alice": {
        "user_id": "660f9511-f30c-52e5-b827-557766551111",
        "password": "alice123",
        "email": "alice@example.com",
        "full_name": "Alice Johnson"
    },
    "bob": {
        "user_id": "770g0622-g41d-63f6-c938-668877662222",
        "password": "bob123",
        "email": "bob@example.com",
        "full_name": "Bob Smith"
    }
}

class LoginData(BaseModel):
    username: str
    password: str

class UserProfile(BaseModel):
    user_id: str
    username: str
    email: str
    full_name: str

class SessionData(BaseModel):
    user_id: str
    timestamp: int

def create_signature(user_id: str, timestamp: int) -> str:
    message = f"{user_id}.{timestamp}".encode('utf-8')
    signature = hmac.new(SECRET_KEY, message, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(signature).decode('utf-8').rstrip('=')

def verify_signature(user_id: str, timestamp: int, signature: str) -> bool:
    expected_signature = create_signature(user_id, timestamp)
    return hmac.compare_digest(expected_signature, signature)

def create_session_token(user_id: str, timestamp: int) -> str:
    signature = create_signature(user_id, timestamp)
    return f"{user_id}.{timestamp}.{signature}"

def parse_session_token(token: str) -> Optional[SessionData]:
    try:
        parts = token.split('.')
        if len(parts) != 3:
            return None
        
        user_id = parts[0]
        timestamp = int(parts[1])
        signature = parts[2]
        
        if not verify_signature(user_id, timestamp, signature):
            return None
        
        return SessionData(user_id=user_id, timestamp=timestamp)
    except (ValueError, IndexError):
        return None

def update_session_if_needed(response: Response, current_timestamp: int, last_activity: int, user_id: str) -> bool:
    time_diff = current_timestamp - last_activity
    
    if time_diff >= 300:
        return False
    elif time_diff >= 180:
        new_timestamp = current_timestamp
        new_token = create_session_token(user_id, new_timestamp)
        
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=300,
            path="/"
        )
        return True
    
    return True

async def get_current_user(request: Request, response: Response) -> dict:
    session_token = request.cookies.get("session_token")
    
    if not session_token:
        raise HTTPException(
            status_code=401,
            detail="Session expired"
        )
    
    session_data = parse_session_token(session_token)
    if not session_data:
        raise HTTPException(
            status_code=401,
            detail="Invalid session"
        )
    
    current_time = int(time.time())
    time_diff = current_time - session_data.timestamp
    
    if time_diff >= 300:
        raise HTTPException(
            status_code=401,
            detail="Session expired"
        )
    
    user_data = None
    username = None
    for uname, data in USERS_DB.items():
        if data["user_id"] == session_data.user_id:
            user_data = data
            username = uname
            break
    
    if not user_data:
        raise HTTPException(
            status_code=401,
            detail="Invalid session"
        )
    
    update_session_if_needed(
        response,
        current_time,
        session_data.timestamp,
        session_data.user_id
    )
    
    return {
        "username": username,
        "user_id": user_data["user_id"],
        "email": user_data["email"],
        "full_name": user_data["full_name"]
    }

@app.post("/login")
def login(response: Response, login_data: LoginData):
    user = USERS_DB.get(login_data.username)
    
    if not user or user["password"] != login_data.password:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )
    
    current_timestamp = int(time.time())
    session_token = create_session_token(user["user_id"], current_timestamp)
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=300,
        path="/"
    )
    
    return {
        "message": "Login successful",
        "username": login_data.username,
        "user_id": user["user_id"]
    }

@app.get("/profile", response_model=UserProfile)
def get_profile(current_user: dict = Depends(get_current_user)):
    return UserProfile(
        user_id=current_user["user_id"],
        username=current_user["username"],
        email=current_user["email"],
        full_name=current_user["full_name"]
    )

@app.post("/logout")
def logout(response: Response):
    response.delete_cookie("session_token", path="/")
    return {"message": "Logout successful"}
