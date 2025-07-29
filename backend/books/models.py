from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional, Dict, List, TYPE_CHECKING
from datetime import datetime, date, timedelta
from sqlalchemy import JSON, Column
from ..topics.models import Topic, UserTopicLink, BookTopicLink
import uuid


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
    topics: List[Topic] = Relationship(back_populates="books", link_model=BookTopicLink)

    custom_topics: List[Dict] = Field(
        default_factory=list, sa_column=Column(JSONB)  # or Column(JSON) for SQLite
    )

    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow
    )  # update updated_at manually on every update.


# class BookText(SQLModel, table=True):
#     id: Optional[int] = Field(default=None, primary_key=True)
#     public_id: uuid.UUID = Field(
#         default_factory=uuid.uuid4, index=True, unique=True, nullable=False
#     )
#     book_id: int = Field(foreign_key="book.id")
#     raw_text: str
#     extracted_at: datetime = Field(default_factory=datetime.utcnow)


# class BookElement(SQLModel, table=True):
#     id: Optional[int] = Field(default=None, primary_key=True)
#     public_id: uuid.UUID = Field(
#         default_factory=uuid.uuid4, index=True, unique=True, nullable=False
#     )
#     book_id: int = Field(foreign_key="book.id")
#     type: str
#     text: Optional[str] = None
#     page_number: Optional[int] = 0
#     order_in_document: int

#     image_url: Optional[str] = None
#     link_url: Optional[str] = None
#     table_data: Optional[str] = None
#     metadata_json: Optional[str] = None
