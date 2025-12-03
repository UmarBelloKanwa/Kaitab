from pydantic import BaseModel, Field
from uuid import UUID
from typing import Optional

class CortexSettingsUpdate(BaseModel):
    is_awakened: bool = Field(default=False)
    auto_post_enabled: bool = Field(default=False)


class Cortex(BaseModel):
    public_id: UUID 
    created_at: str
    updated_at: str 

    author_public_id: UUID = Field(foreign_key="authorprofile.public_id")
    
    setting: CortexSettingsUpdate