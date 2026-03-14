from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Any
from datetime import datetime

from core.database import get_database
from core.security import verify_password, get_password_hash, create_access_token
from models.user import UserCreate, UserLogin, UserResponse
from api.deps import get_current_user

router = APIRouter()

class TokenResponse(BaseModel):
    token: str
    user: UserResponse

@router.post("/register", response_model=TokenResponse)
async def register(user_in: UserCreate) -> Any:
    db = get_database()
    
    # Check if user exists
    existing_user = await db["users"].find_one({"email": user_in.email})
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="User already exists with this email"
        )
        
    hashed_password = get_password_hash(user_in.password)
    new_user = {
        "name": user_in.name,
        "email": user_in.email,
        "role": user_in.role,
        "avatar": user_in.avatar,
        "hashed_password": hashed_password,
        "createdAt": datetime.utcnow(),
        "updatedAt": datetime.utcnow()
    }
    
    result = await db["users"].insert_one(new_user)
    created_user = await db["users"].find_one({"_id": result.inserted_id})
    
    # Create token
    access_token = create_access_token(subject=str(result.inserted_id))
    
    user_response = UserResponse(**{**created_user, "_id": str(created_user["_id"])})
    return {"token": access_token, "user": user_response}


@router.post("/login", response_model=TokenResponse)
async def login(user_credentials: UserLogin) -> Any:
    db = get_database()
    
    user_doc = await db["users"].find_one({"email": user_credentials.email})
    if not user_doc:
        raise HTTPException(status_code=400, detail="Invalid Credentials")
        
    if not verify_password(user_credentials.password, user_doc["hashed_password"]):
        raise HTTPException(status_code=400, detail="Invalid Credentials")
        
    access_token = create_access_token(subject=str(user_doc["_id"]))
    user_response = UserResponse(**{**user_doc, "_id": str(user_doc["_id"])})
    
    return {"token": access_token, "user": user_response}

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: UserResponse = Depends(get_current_user)) -> Any:
    return current_user
