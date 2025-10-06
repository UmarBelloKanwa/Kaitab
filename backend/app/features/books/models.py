from sqlmodel import SQLModel, Field, Relationship, Column, Text, JSON
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional, Dict, List, TYPE_CHECKING
from datetime import datetime
from app.features.topics.models import BookTopicLink
from sqlalchemy.orm import Mapped
from .constants import ReactionType, VisibilityType
from pydantic import HttpUrl
import uuid

if TYPE_CHECKING:
    from ..topics.models import Topic
    from ..users.models import User


class Book(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    slug: str = Field(index=True, unique=True, nullable=False)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )

    author: str = Field(..., min_length=3)
    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id", nullable=False
    )  # who uploaded the book

    chapters: Mapped[List["BookChapter"]] = Relationship(back_populates="book")

    file_url: HttpUrl = Field(nullable=False)
    cover_photo_url: HttpUrl = Field(nullable=False)
    main_photo_url: HttpUrl = Field(nullable=False)
    name: str = Field(nullable=False)
    description: str = Field(default=None)

    topics: Mapped[List["Topic"]] = Relationship(
        back_populates="books", link_model=BookTopicLink
    )

    custom_topics: List[Dict] = Field(default_factory=list, sa_column=Column(JSONB))

    comments: Mapped[List["BookComment"]] = Relationship(back_populates="book")

    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    followers: List["BookFollower"] = Relationship(back_populates="book")
    posts: List["BookPost"] = Relationship(back_populates="book")


class BookFollower(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    book_public_id: uuid.UUID = Field(foreign_key="book.public_id")
    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id", nullable=False, index=True
    )  # the follower
    created_at: datetime = Field(default_factory=datetime.utcnow)

    book: "Book" = Relationship(back_populates="followers")


class BookComment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    book_public_id: Optional[uuid.UUID] = Field(
        default=None, foreign_key="book.public_id"
    )
    user_public_id: uuid.UUID = Field(foreign_key="user.public_id", nullable=False)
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
    user_public_id: uuid.UUID = Field(foreign_key="user.public_id", nullable=False)
    comment_text: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    chapter: "BookChapter" = Relationship(back_populates="comments")
    user: "User" = Relationship(back_populates="chapter_comments")


class BookChapterReaction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    chapter_public_id: uuid.UUID = Field(foreign_key="bookchapter.public_id")
    user_public_id: uuid.UUID = Field(foreign_key="user.public_id", nullable=False)

    reaction_type: ReactionType = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    chapter: "BookChapter" = Relationship(back_populates="reactions")


# Social features for books


class BookPost(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )

    book_public_id: uuid.UUID = Field(foreign_key="book.public_id", nullable=False)

    # media_url: Optional[str] = Field(default=None)  # image/video/file
    content: str = Field(sa_column=Column(Text, nullable=False))
    visibility: VisibilityType = Field(
        default=VisibilityType.PUBLIC
    )  # public | friends | private
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # relationships
    comments: List["BookPostComment"] = Relationship(
        back_populates="post", sa_relationship_kwargs={"cascade": "all, delete"}
    )
    likes: List["BookPostLike"] = Relationship(
        back_populates="post", sa_relationship_kwargs={"cascade": "all, delete"}
    )

    book: "Book" = Relationship(back_populates="posts")


class BookPostLike(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    post_public_id: uuid.UUID = Field(foreign_key="bookpost.public_id", nullable=False)
    user_public_id: uuid.UUID = Field(foreign_key="user.public_id", nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # relationships
    post: Optional[BookPost] = Relationship(back_populates="likes")


class BookPostComment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    post_public_id: uuid.UUID = Field(foreign_key="bookpost.public_id", nullable=False)
    user_public_id: uuid.UUID = Field(foreign_key="user.public_id", nullable=False)
    comment_text: str = Field(
        sa_column=Column(Text, nullable=False),
        max_length=1500,
        description="User comment text",
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # relationships
    post: Optional[BookPost] = Relationship(back_populates="comments")
    user: "User" = Relationship(back_populates="book_post_comments")
