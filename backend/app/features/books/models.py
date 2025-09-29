from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional, Dict, List, TYPE_CHECKING
from datetime import datetime
from sqlalchemy import JSON, Column
from app.features.topics.models import BookTopicLink
from sqlalchemy.orm import Mapped
from .constants import ReactionType
import uuid

if TYPE_CHECKING:
    from topics.models import Topic
    from ..users.models import User


class Book(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    slug: str = Field(index=True, unique=True, nullable=False)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )

    author: str = Field(..., min_length=3)
    user_id: str  # uuid

    # chapters relationship
    chapters: List["BookChapter"] = Relationship(back_populates="book")

    file_url: str
    cover_photo_url: str
    main_photo_url: str
    name: str = Field(nullable=False)
    description: str = Field(default=None)

    topics: Mapped[List["Topic"]] = Relationship(
        back_populates="books", link_model=BookTopicLink
    )

    custom_topics: List[Dict] = Field(default_factory=list, sa_column=Column(JSONB))

    # book-level comments
    comments: List["BookComment"] = Relationship(back_populates="book")

    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    followers: list["BookFollower"] = Relationship(back_populates="book")


class BookFollower(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    book_id: int = Field(foreign_key="book.id")
    user_id: str = Field(nullable=False, index=True)  # the follower
    created_at: datetime = Field(default_factory=datetime.utcnow)

    book: "Book" = Relationship(back_populates="followers")


class BookComment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    book_id: Optional[int] = Field(default=None, foreign_key="book.id")
    user_id: str = Field(nullable=False)
    comment_text: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # link back to book
    book: "Book" = Relationship(back_populates="comments")
    user: "User" = Relationship(back_populates="comments")


class BookChapter(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    book_id: Optional[int] = Field(default=None, foreign_key="book.id")
    title: str = Field(..., min_length=3)
    content: Dict = Field(default_factory=dict, sa_column=Column(JSON))

    # back to Book
    book: "Book" = Relationship(back_populates="chapters")

    # chapter-level comments
    comments: List["BookChapterComment"] = Relationship(back_populates="chapter")

    # reactions per chapter
    reactions: List["BookChapterReaction"] = Relationship(back_populates="chapter")

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # If you want aggregated counts also:
    reaction_counts: Dict[str, int] = Field(
        default_factory=dict, sa_column=Column(JSONB)
    )


class BookChapterComment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    chapter_id: int = Field(foreign_key="bookchapter.id")
    user_id: str = Field(nullable=False)
    comment_text: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # link back to chapter
    chapter: "BookChapter" = Relationship(back_populates="comments")
    user: "User" = Relationship(back_populates="chapter_comments")

class BookChapterReaction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    chapter_id: int = Field(foreign_key="bookchapter.id")
    user_id: str = Field(nullable=False)

    # example: 'love', 'like', 'insightful', 'confused'
    reaction_type: ReactionType = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # link back to chapter
    chapter: "BookChapter" = Relationship(back_populates="reactions")
