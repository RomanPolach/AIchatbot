from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentUploadResponse(BaseModel):
    id: str
    file_name: str
    storage_path: str
    storage_url: str
    total_pages: int
    total_chunks: int
    created_at: datetime


class DocumentMetadata(BaseModel):
    id: str
    file_name: str
    storage_url: str
    total_pages: int
    created_at: datetime


class DocumentPage(BaseModel):
    page_number: int
    base64_image: str
