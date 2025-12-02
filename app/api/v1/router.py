from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, posts, documents, chat, database

api_router = APIRouter()

api_router.include_router(auth.router, tags=["Authentication"])
api_router.include_router(users.router, tags=["Users"])
api_router.include_router(posts.router, tags=["Posts"])
api_router.include_router(documents.router, tags=["Documents"])
api_router.include_router(database.router, tags=["Database"])
api_router.include_router(chat.router, tags=["Chat"])
