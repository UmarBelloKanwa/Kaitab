from pydantic import BaseModel, Field, field_validator
from uuid import UUID
from typing import Optional
from datetime import datetime
from .constant import ModelName

class CortexSettingsUpdate(BaseModel):
    is_awakened: bool = Field(default=False)
    auto_post_enabled: bool = Field(default=False)
    
    model_config = {"from_attributes": True}


class Cortex(BaseModel):
    public_id: UUID
    created_at: str
    updated_at: str

    author_public_id: UUID 
    
    setting: CortexSettingsUpdate

    model_config = {"from_attributes": True}



class QueryInput(BaseModel):
    question: str
    session_id: str = Field(default=None)
    model: ModelName = Field(default=ModelName.GEMINI_FLASH)

class QueryResponse(BaseModel):
    answer: str
    session_id: str
    model: ModelName

class DocumentInfo(BaseModel):
    id: int
    filename: str
    upload_timestamp: datetime

    file_size: int  # New field
    content_type: str  # New field

