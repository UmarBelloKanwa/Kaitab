from sqlmodel import SQLModel, Field, Relationship, Column, Enum as SQLAEnum
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, date
from ..topics.models import Topic, UserTopicLink
from ..files.constants import Buckets
import uuid

if TYPE_CHECKING:
    from ..books.models import BookComment, BookChapterComment
    from ..posts.models import AuthorPostComment
    from ..articles.models import ArticleComment, ArticleReaction

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow
    )  # update updated_at manually on every update.

    contact: str = Field(index=True, unique=True, nullable=False)  # email or phone
    hashed_password: str = Field(nullable=False)

    full_name: Optional[str] = Field(default=None, max_length=100)
    birth_date: Optional[date] = Field(default=None)
   
    # Relationship
    files: List["UserFile"] = Relationship(
        back_populates="user"
    )
    topics: List[Topic] = Relationship(back_populates="users", link_model=UserTopicLink)
    comments: List["BookComment"] = Relationship(back_populates="user")
    chapter_comments: List["BookChapterComment"] = Relationship(back_populates="user")
    post_comments: List["AuthorPostComment"] = Relationship(back_populates="user")

    article_comments: List["ArticleComment"] = Relationship(back_populates="user")
    article_reactions: List["ArticleReaction"] = Relationship(back_populates="user")


    @property
    def contact_type(self) -> str:
        return "email" if "@" in self.contact else "phone"

class UserFile(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_public_id: uuid.UUID = Field(foreign_key="user.public_id")
    bucket: Buckets = Field(sa_column=Column(SQLAEnum(Buckets), nullable=False))
    path: str = Field(
        ...,
        # pattern=rf"^({'|'.join([b.value for b in Buckets])})/",
        description="Path must start with one of the enum members (e.g. 'public-assets/books/...')."
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship back to User
    user: Optional[User] = Relationship(
        back_populates="files"
    )
