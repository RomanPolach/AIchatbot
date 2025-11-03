from pydantic import BaseModel

class Post(BaseModel):
    id: str
    title: str
    content: str
    user_id: str
    created_at: str
