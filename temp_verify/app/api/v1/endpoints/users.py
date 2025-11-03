from fastapi import APIRouter, Depends
from app.schemas.user import UserResponse
from app.dependencies import get_current_user

router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current authenticated user's info"""
    return current_user
