from sqlmodel import SQLModel, Field, Relationship
from uuid import uuid4, UUID
from ..authors.models import AuthorProfile
from datetime import datetime
from typing import Optional

# User → owns the soul (archetype + tags)
# Cortex → is the living, evolving super-intelligence that inherits and expresses that soul

class Cortex(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    public_id: UUID = Field(default_factory=lambda: uuid4(), index=True, unique=True)
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    
    author_public_id: UUID = Field(foreign_key="authorprofile.public_id")
    author: AuthorProfile = Relationship(back_populates="cortex")
    
    setting: Optional["CortexSetting"] = Relationship(
        back_populates="cortex",
        sa_relationship_kwargs={"lazy": "joined"}  # always load settings
    )

class CortexSetting(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    cortex_id: int = Field(foreign_key="cortex.id")

    is_awakened: bool = Field(default=False)
    auto_post_enabled: bool = Field(default=False)

    cortex: Cortex = Relationship(back_populates="setting")