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
    # model: ModelName = Field(default=ModelName.GEMINI_FLASH)

class QueryResponse(BaseModel):
    answer: str
    session_id: str
   # model: ModelName

class ChatSessionSummary(BaseModel):
    session_id: UUID
    last_message: str
    last_updated: datetime

class ChatMessage(BaseModel):
    role: str  # "user" | "assistant"
    content: str
    created_at: datetime
