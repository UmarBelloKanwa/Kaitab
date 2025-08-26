from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional, Dict, List, TYPE_CHECKING
from datetime import datetime, date, timedelta
from sqlalchemy import JSON, Column
from app.features.topics.models import UserTopicLink, BookTopicLink
from sqlalchemy.orm import Mapped, mapped_column
import uuid

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from topics.models import Topic  # or wherever your Topic class is


class Book(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    slug: str = Field(index=True, unique=True, nullable=False)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )

    author: str = Field(..., min_length=3)
    user_id: str
    content: Dict = Field(default_factory=dict, sa_column=Column(JSON))

    file_url: str
    cover_photo_url: str
    main_photo_url: str
    name: str = Field(nullable=False)
    description: str = Field(default=None)

    topics: Mapped[List["Topic"]] = Relationship(
        back_populates="books", link_model=BookTopicLink
    )

    custom_topics: List[Dict] = Field(
        default_factory=list, sa_column=Column(JSONB)  # or Column(JSON) for SQLite
    )

    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow
    )  # update updated_at manually on every update.
