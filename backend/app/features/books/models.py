from sqlmodel import SQLModel, Field, Relationship, Column, JSON
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional, Dict, List, TYPE_CHECKING, Any
from datetime import datetime
from app.features.topics.models import BookTopicLink
from sqlalchemy.orm import Mapped
from .constants import ReactionType
import uuid

if TYPE_CHECKING:
    from ..topics.models import Topic
    from ..users.models import User
    from ..posts.models import AuthorPost
    from ..authors.models import AuthorProfile


class Book(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    slug: str = Field(index=True, unique=True, nullable=False)
    public_id: uuid.UUID = Field(index=True, unique=True, nullable=False) # default_factory=uuid.uuid4
    
    # NEW metadata field (using PostgreSQL JSONB for flexibility)
    extra_metadata: Dict[str, Any] = Field(
        default_factory=dict,
        sa_column=Column(JSONB)
    )
    # author_name: str = Field(..., min_length=3)
    author_public_id: uuid.UUID = Field(
        foreign_key="authorprofile.public_id", nullable=False
    )  # author of the book

    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id", nullable=False
    )  # who uploaded the book

    chapters: Mapped[List["BookChapter"]] = Relationship(back_populates="book")

    cover_photo_url: str = Field(nullable=False)
    main_photo_url: str = Field(nullable=False)
    name: str = Field(nullable=False)
    description: str = Field(default=None)

    topics: Mapped[List["Topic"]] = Relationship(
        back_populates="books", link_model=BookTopicLink
    )

    custom_topics: List[Dict] = Field(default_factory=list, sa_column=Column(JSONB))

    comments: Mapped[List["BookComment"]] = Relationship(back_populates="book")

    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # followers: List["BookFollower"] = Relationship(back_populates="book")
    posts: List["AuthorPost"] = Relationship(back_populates="book")
    author: "AuthorProfile" = Relationship(back_populates="books")



# class BookFollower(SQLModel, table=True):
#     id: Optional[int] = Field(default=None, primary_key=True)
#     book_public_id: uuid.UUID = Field(foreign_key="book.public_id")
#     user_public_id: uuid.UUID = Field(
#         foreign_key="user.public_id", nullable=False, index=True
#     )  # the follower
#     created_at: datetime = Field(default_factory=datetime.utcnow)

#     book: "Book" = Relationship(back_populates="followers")


class BookComment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    book_public_id: Optional[uuid.UUID] = Field(
        default=None, foreign_key="book.public_id"
    )
    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id", nullable=False
    )  # the commenter
    comment_text: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    book: "Book" = Relationship(back_populates="comments")
    user: "User" = Relationship(back_populates="comments")


class BookChapter(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    book_public_id: Optional[uuid.UUID] = Field(
        default=None, foreign_key="book.public_id"
    )
    title: str = Field(..., min_length=3)
    content: Dict = Field(default_factory=dict, sa_column=Column(JSON))

    book: "Book" = Relationship(back_populates="chapters")

    comments: Mapped[list["BookChapterComment"]] = Relationship(
        back_populates="chapter"
    )

    reactions: Mapped[list["BookChapterReaction"]] = Relationship(
        back_populates="chapter"
    )

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    reaction_counts: Dict[str, int] = Field(
        default_factory=dict, sa_column=Column(JSONB)
    )


class BookChapterComment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    chapter_public_id: uuid.UUID = Field(foreign_key="bookchapter.public_id")
    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id", nullable=False
    )  # the commenter
    comment_text: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    chapter: "BookChapter" = Relationship(back_populates="comments")
    user: "User" = Relationship(back_populates="chapter_comments")


class BookChapterReaction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    chapter_public_id: uuid.UUID = Field(foreign_key="bookchapter.public_id")
    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id", nullable=False
    )  # the reactor

    reaction_type: ReactionType = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    chapter: "BookChapter" = Relationship(back_populates="reactions")
