from sqlmodel import SQLModel, Field, Relationship, Column
from sqlalchemy.orm import Mapped
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from typing import Optional, List, Dict, TYPE_CHECKING
import uuid
from sqlalchemy import Column
from pgvector.sqlalchemy import Vector

if TYPE_CHECKING:
    from app.features.authors.models import AuthorProfile
    from ..users.models import User


# One Author → Many Collections

# AuthorProfile.collections → List[Collection]

# Collection.author → single AuthorProfile

# One Collection → Many Articles

# Collection.articles → List[Article]

# Article.collection → single Collection (optional)

# One Author → Many Articles

# AuthorProfile.articles → List[Article]

# Article.author → single AuthorProfile

# ARTICLE
class Article(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        index=True,
        unique=True,
        nullable=False
    )
    author_public_id: uuid.UUID = Field(
        foreign_key="authorprofile.public_id",
        nullable=False
    )

    # FK → Collection
    collection_id: Optional[int] = Field(
        default=None,
        foreign_key="collection.id",
        index=True
    )

    cover_photo_url: Optional[str] = Field(default=None)
    title: Optional[str] = Field(default=None)
    subtitle: Optional[str] = Field(default=None)

    # JSONB data (tiptap content, etc)
    content: Dict = Field(
        default_factory=dict,
        sa_column=Column(JSONB)
    )

    preview_text: str 

    model: Optional[str] = Field(default=None)
    embedding: Optional[List[float]] = Field(sa_column=Column(Vector()), default=None) # It can be google or openai 


    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    author: "AuthorProfile" = Relationship(back_populates="articles")
    collection: Optional["Collection"] = Relationship(back_populates="articles")
    comments: Mapped[List["ArticleComment"]] = Relationship(back_populates="article")
    reactions: Mapped[List["ArticleReaction"]] = Relationship(back_populates="article")
    


# COLLECTION
class Collection(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    author_public_id: uuid.UUID = Field(
        foreign_key="authorprofile.public_id",
        nullable=False
    )

    cover_photo_url: str = Field(nullable=False)
    name: str = Field(nullable=False)
    description: Optional[str] = Field(default=None)

    # One author → Many collections
    author: "AuthorProfile" = Relationship(back_populates="collections")

    # One collection → Many articles
    articles: List[Article] = Relationship(back_populates="collection")



# ------------------------
# COMMENT
# ------------------------
class ArticleComment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    article_public_id: uuid.UUID = Field(
        foreign_key="article.public_id",
        nullable=False
    )
    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id",
        nullable=False
    )

    comment_text: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relations
    article: "Article" = Relationship(back_populates="comments")
    user: "User" = Relationship(back_populates="article_comments")


# REACTION
class ArticleReaction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    article_public_id: uuid.UUID = Field(
        foreign_key="article.public_id",
        nullable=False
    )
    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id",
        nullable=False
    )

    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relations
    article: "Article" = Relationship(back_populates="reactions")
    user: "User" = Relationship(back_populates="article_reactions")
