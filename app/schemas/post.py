from pydantic import BaseModel

class Post(BaseModel):
    id: str
    title: str
    content: str
    user_id: int
    created_at: str
