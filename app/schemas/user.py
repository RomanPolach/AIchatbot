from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
import os

class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2, max_length=100)

    @field_validator('email')
    @classmethod
    def validate_domain(cls, v: str) -> str:
        allowed_domains_str = os.getenv('ALLOWED_EMAIL_DOMAINS')
        
        # If env var is not set or empty, allow all domains
        if not allowed_domains_str or not allowed_domains_str.strip():
            return v
            
        # Parse allowed domains (comma separated)
        allowed_domains = [d.strip().lower() for d in allowed_domains_str.split(',') if d.strip()]
        
        if not allowed_domains:
            return v
            
        # Check if email ends with any of the allowed domains
        # We check ends_with(f"@{d}") to ensure we match the full domain part
        # e.g. "post.cz" matches "user@post.cz" but not "user@fake-post.cz"
        if not any(v.lower().endswith(f"@{d}") for d in allowed_domains):
            raise ValueError(f'Registration is restricted to the following domains: {", ".join(allowed_domains)}')
            
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    is_active: bool
    created_at: Optional[str] = None
