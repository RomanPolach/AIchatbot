from fastapi import APIRouter, Depends, status
from supabase import Client
from app.schemas.user import UserRegister, UserLogin, UserResponse
from app.schemas.token import Token
from app.services import auth_service
from app.db.supabase import get_supabase

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister, supabase: Client = Depends(get_supabase)):
    """Register a new user"""
    return auth_service.register_user(user_data, supabase)

@router.get("/verify")
async def verify(token: str, supabase: Client = Depends(get_supabase)):
    """Verify email address"""
    return auth_service.verify_email(token, supabase)

@router.post("/login", response_model=Token)
async def login(credentials: UserLogin, supabase: Client = Depends(get_supabase)):
    """Login and get access token"""
    return auth_service.login_user(credentials, supabase)
