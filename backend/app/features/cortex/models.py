from sqlmodel import SQLModel, Field, Relationship
from uuid import uuid4, UUID
from ..authors.models import AuthorProfile
from datetime import datetime
from typing import Optional, List, Dict
from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB
from pgvector.sqlalchemy import Vector
from .constant import ModelName
from sqlalchemy import Column, DateTime
from ..subscriptions.constant import SubscriptionPlanType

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

    # ✅ New relationship
    usage: list["CortexUsage"] = Relationship(back_populates="cortex")

class CortexSetting(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    cortex_id: int = Field(foreign_key="cortex.id")

    is_awakened: bool = Field(default=False)
    auto_post_enabled: bool = Field(default=False)

    cortex: Cortex = Relationship(back_populates="setting")

class CortexChatLogs(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    user_public_id: UUID = Field(foreign_key="user.public_id", index=True)
    session_id: UUID 
    user_query: str
    ai_response: str

    cortex_id: int = Field(foreign_key="cortex.id", index=True)
    cortex: Cortex = Relationship()
    
    model: str = Field(default=ModelName.GEMINI_FLASH.value)
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    

class ArticleChunk(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    article_id: int = Field(foreign_key="article.id", index=True)
    author_public_id: UUID = Field(nullable=False, index=True)

    chunk_index: int
    text: str

    embedding_model: str = Field(index=True)  # e.g. "text-embedding-004"

    embedding: List[float] = Field(
        sa_column=Column(Vector(768))  # ✅ FIXED SIZE Google
    )

    meta_data: Dict = Field(default_factory=dict, sa_column=Column(JSONB))

class CortexUsage(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    # Link to user
    user_id: UUID = Field(
        nullable=False,
        index=True,
        foreign_key="user.public_id",  # adjust if needed
    )


    # Link to cortex
    cortex_id: int = Field(
        nullable=False,
        index=True,
        foreign_key="cortex.id",
    )
    cortex: Optional[Cortex] = Relationship(back_populates="usage")

    # Daily limits
    messages_today: int = Field(default=0, nullable=False)

    # Monthly cost-based limit
    tokens_used_month: int = Field(default=0, nullable=False)

    # Reset tracking
    last_daily_reset: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=Column(DateTime, nullable=False),
    )

    last_monthly_reset: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=Column(DateTime, nullable=False),
    )

    # Subscription plan
    plan: SubscriptionPlanType = Field(
        default=SubscriptionPlanType.free,
        nullable=False,
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=Column(DateTime, nullable=False),
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column=Column(
            DateTime,
            nullable=False,
            onupdate=datetime.utcnow,
        ),
    )