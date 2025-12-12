from sqlmodel import SQLModel, Field, Column, Relationship
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional, List
from .schemas import SocialLink
from datetime import date, datetime
from typing import List, TYPE_CHECKING
from .constant import AuthorRole, SubscriptionPlan
import uuid

if TYPE_CHECKING:
    from ..books.models import Book
    from ..posts.models import AuthorPost
    from ..cortex.models import Cortex
    from ..articles.models import Collection, Article


class AuthorSubscription(SQLModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    subscriber_id: str  # the user who subscribes
    author_id: str      # the creator/author they follow
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AuthorProfile(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(default_factory=uuid.uuid4, index=True, unique=True)
    handle: str = Field(unique=True, index=True)

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id", index=True, unique=True
    )

    name: str = Field(..., max_length=100)
    contact: str = Field(..., max_length=100)
    birth_date: date = Field(...)

    profile_picture: Optional[str] = Field(default=None)
    cover_photo: Optional[str] = Field(default=None)
    short_bio: Optional[str] = Field(default=None, max_length=200)
    location: Optional[str] = Field(default=None, max_length=100)
    expertise_area: Optional[str] = Field(default=None, max_length=200)
    about_self: Optional[str] = Field(default=None, max_length=1000)
    social_links: Optional[List[dict]] = Field(
        default=None, sa_column=Column(JSONB) # SocialLink
    )

    # === SOUL OF THE HUMAN ===
    role: Optional[AuthorRole] = Field(default=None, index=True)
    tags: Optional[List[str]] = Field(default=None, sa_column=Column("tags", JSONB))

    followers: List["AuthorFollower"] = Relationship(back_populates="author")
    collections: Optional[List["Collection"]] = Relationship(back_populates="author")
    articles: List["Article"] = Relationship(back_populates="author")
    books: List["Book"] = Relationship(back_populates="author")
    posts: List["AuthorPost"] = Relationship(back_populates="author")
    cortex: Optional["Cortex"] = Relationship(back_populates="author")


    # subscription_plan: SubscriptionPlan = Field(default=SubscriptionPlan.FREE.value)  # free, pro, premium
    # subscription_expire_at: datetime | None = Field(default=None)

    # # Optional extras:
    # auto_renew: bool = True


class AuthorFollower(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    author_public_id: uuid.UUID = Field(foreign_key="authorprofile.public_id")
    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id", nullable=False, index=True
    )  # the follower
    created_at: datetime = Field(default_factory=datetime.utcnow)

    author: "AuthorProfile" = Relationship(back_populates="followers")
