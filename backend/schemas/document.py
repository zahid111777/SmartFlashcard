from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class DocumentResponse(BaseModel):
    id: int
    user_id: int
    title: str
    original_filename: str
    file_type: str
    page_count: int
    upload_status: str
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentDetail(DocumentResponse):
    extracted_text: Optional[str] = None
