from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional
from datetime import datetime

class CortexSettingsUpdate(BaseModel):
    is_awakened: bool = Field(default=False)
    auto_post_enabled: bool = Field(default=False)
    
    model_config = {"from_attributes": True}


class Cortex(BaseModel):
    public_id: UUID
    created_at: datetime
    updated_at: datetime

    author_public_id: UUID 
    
    setting: CortexSettingsUpdate

    model_config = {"from_attributes": True}