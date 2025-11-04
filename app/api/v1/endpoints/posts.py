from fastapi import APIRouter, Depends, HTTPException
from supabase import Client
from typing import List
from app.schemas.post import Post
from app.dependencies import get_current_user
from app.db.supabase import get_supabase

router = APIRouter()

@router.get("/posts", response_model=List[Post])
async def get_posts(
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """Get all posts (protected - requires authentication)"""
    response = supabase.table("posts").select("*").execute()
    return response.data

@router.get("/posts/user/{user_id}", response_model=List[Post])
async def get_posts_by_user(
    user_id: int,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """Get all posts by specific user (protected - requires authentication)"""
    response = supabase.table("posts")\
        .select("*")\
        .eq("user_id", user_id)\
        .execute()
    return response.data

@router.post("/posts")
async def create_post(
    title: str,
    content: str,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """Create a new post (protected - requires authentication)"""
    new_post = {
        "title": title,
        "content": content,
        "user_id": current_user["id"]
    }
    
    response = supabase.table("posts").insert(new_post).execute()
    
    if not response.data:
        raise HTTPException(status_code=400, detail="Failed to create post")
    
    return response.data[0]
