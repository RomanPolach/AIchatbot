from fastapi import HTTPException, status
from supabase import Client
from app.schemas.user import UserRegister, UserLogin
from app.core.security import hash_password, verify_password, create_access_token
from app.core.email import send_verification_email
import uuid

def register_user(user_data: UserRegister, supabase: Client):
    """Register a new user"""
    existing_user = supabase.table("users").select("id").eq("email", user_data.email).execute()
    
    if existing_user.data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    hashed_password = hash_password(user_data.password)
    verification_token = str(uuid.uuid4())
    
    new_user = {
        "email": user_data.email,
        "hashed_password": hashed_password,
        "full_name": user_data.full_name,
        "is_active": False,
        "verification_token": verification_token
    }
    
    response = supabase.table("users").insert(new_user).execute()
    
    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user"
        )
    
    # Send verification email
    send_verification_email(user_data.email, verification_token)
    
    return response.data[0]

def verify_email(token: str, supabase: Client):
    """Verify user email with token"""
    # Find user with this token
    response = supabase.table("users").select("*").eq("verification_token", token).execute()
    
    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification token"
        )
        
    user = response.data[0]
    
    # Update user to active and clear token
    update_response = supabase.table("users").update({
        "is_active": True,
        "verification_token": None
    }).eq("id", user["id"]).execute()
    
    if not update_response.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify email"
        )
        
    return {"message": "Email verified successfully"}

def login_user(credentials: UserLogin, supabase: Client):
    """Login user and return access token"""
    response = supabase.table("users").select("*").eq("email", credentials.email).execute()
    
    if not response.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    user = response.data[0]
    
    if not verify_password(credentials.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )
    
    access_token = create_access_token(data={"user_id": user["id"], "email": user["email"]})
    
    return {"access_token": access_token, "token_type": "bearer"}
