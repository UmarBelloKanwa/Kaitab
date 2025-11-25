from sqlmodel import SQLModel, Field, Relationship, Column, Text
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from .constants import VisibilityType
import uuid

if TYPE_CHECKING:
    from ..books.models import Book
    from ..authors.models import AuthorProfile
    from ..users.models import User


class AuthorPost(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    
    # **Crucial Fix:** This is the foreign key column that links Post to AuthorProfile
    author_public_id: uuid.UUID = Field(default=None, foreign_key="authorprofile.public_id")
    book_public_id: uuid.UUID = Field(foreign_key="book.public_id", nullable=True)
    
    # Flags:
    is_book_post: bool = Field(default=False, nullable=False)
    is_human: bool = Field(default=True, nullable=False)

    # media_url: Optional[str] = Field(default=None)  # image/video/file
    content: str = Field(sa_column=Column(Text, nullable=False))
    visibility: VisibilityType = Field(
        default=VisibilityType.PUBLIC
    )  # public | friends | private
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # relationships
    comments: List["AuthorPostComment"] = Relationship(
        back_populates="post", sa_relationship_kwargs={"cascade": "all, delete"}
    )
    likes: List["AuthorPostLike"] = Relationship(
        back_populates="post", sa_relationship_kwargs={"cascade": "all, delete"}
    )

    book: Optional["Book"] = Relationship(back_populates="posts")
    author: "AuthorProfile" = Relationship(back_populates="posts")




class AuthorPostLike(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    post_public_id: uuid.UUID = Field(foreign_key="authorpost.public_id", nullable=False)
    user_public_id: uuid.UUID = Field(foreign_key="user.public_id", nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # relationships
    post: Optional[AuthorPost] = Relationship(back_populates="likes")


class AuthorPostComment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    post_public_id: uuid.UUID = Field(foreign_key="authorpost.public_id", nullable=False)
    # Commentor
    user_public_id: uuid.UUID = Field(foreign_key="user.public_id", nullable=False)
    comment_text: str = Field(
        sa_column=Column(Text, nullable=False),
        max_length=1500,
        description="User comment text",
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # relationships
    post: Optional[AuthorPost] = Relationship(back_populates="comments")
    user: "User" = Relationship(back_populates="post_comments")
