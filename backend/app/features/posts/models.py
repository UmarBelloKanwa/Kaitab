from sqlmodel import SQLModel, Field, Relationship, Column, Text
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from .constants import VisibilityType
import uuid

if TYPE_CHECKING:
    from ..books.models import Book
    from ..users.models import User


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
