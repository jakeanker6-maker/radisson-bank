from fastapi import APIRouter, HTTPException, Response, Request
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime, timezone
from bson import ObjectId

from database import db
from models import UserCreate, UserResponse
from auth import verify_password, get_password_hash, generate_session_id, create_expiry_time

router = APIRouter(prefix="/api/auth", tags=["auth"])

class UserLoginSimple(BaseModel):
    email: str
    password: str

@router.post("/login")
async def login(response: Response, request: Request):
    """Login with raw JSON body"""
    try:
        body = await request.json()
    except Exception as e:
        print(f"JSON parse error: {e}")
        return {"detail": "Invalid JSON"}
    
    print(f"Login body: {body}")
    
    # Validate required fields
    email = body.get('email', '')
    password = body.get('password', '')
    
    if not email or not password:
        print("Missing email or password")
        return {"detail": "Email and password required"}, 400
    
    credentials = UserLoginSimple(email=email, password=password)
    user = await db.db.users.find_one({"email": credentials.email, "is_active": True})
    
    if not user:
        print(f"User not found: {credentials.email}")
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    if not verify_password(credentials.password, user["password_hash"]):
        print(f"Password verification failed for: {credentials.email}")
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user or not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    session_id = generate_session_id()
    expires_at = create_expiry_time(24)

    session_doc = {
        "session_id": session_id,
        "user_id": str(user["_id"]),
        "created_at": datetime.now(timezone.utc),
        "expires_at": expires_at,
        "ip_address": request.client.host,
        "user_agent": request.headers.get("user-agent", "")
    }

    await db.db.sessions.insert_one(session_doc)

    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        expires=expires_at
    )

    return {"message": "Login successful", "user_id": str(user["_id"]), "user": {"email": user.get("email"), "role": user.get("role", "user"), "first_name": user.get("first_name", ""), "last_name": user.get("last_name", "")}}


@router.post("/logout")
async def logout(response: Response, request: Request):
    session_id = request.cookies.get("session_id")
    if session_id:
        await db.db.sessions.delete_one({"session_id": session_id})

    response.delete_cookie("session_id")
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
async def get_current_user(request: Request):
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")

    session = await db.db.sessions.find_one({
        "session_id": session_id,
        "expires_at": {"$gt": datetime.now(timezone.utc)}
    })

    if not session:
        raise HTTPException(status_code=401, detail="Session expired or invalid")

    user = await db.db.users.find_one({"_id": ObjectId(session["user_id"]), "is_active": True})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return UserResponse(
        id=str(user["_id"]),
        email=user["email"],
        first_name=user["first_name"],
        last_name=user["last_name"],
        phone=user.get("phone"),
        created_at=user["created_at"],
        preferences=user["preferences"],
        addresses=user["addresses"]
    )