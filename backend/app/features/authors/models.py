from sqlmodel import SQLModel, Field, Column, Relationship
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional, List

from app.features.subscriptions.models import Subscription
from .schemas import SocialLink
from datetime import date, datetime
from typing import List, TYPE_CHECKING
from .constant import AuthorRole
from ..subscriptions.constant import StripeStatus
import uuid

if TYPE_CHECKING:
    from ..books.models import Book
    from ..posts.models import AuthorPost
    from ..cortex.models import Cortex
    from ..articles.models import Collection, Article
    from ..subscriptions.models import Subscription, SubscriptionPlan, SubscriptionBenefit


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

    monetization_enabled: bool = Field(default=False, index=True)
    # === SOUL OF THE HUMAN ===
    role: Optional[AuthorRole] = Field(default=None, index=True)
    tags: Optional[List[str]] = Field(default=None, sa_column=Column("tags", JSONB))

    # Stripe
    stripe_account_id: Optional[str] = Field(index=True)
    stripe_status: StripeStatus = Field(default=StripeStatus.not_connected)

    plans: List["SubscriptionPlan"] = Relationship(back_populates="creator") # Created by author
    benefits: list["SubscriptionBenefit"] = Relationship(
        back_populates="creator"
    )

    # New relationship for free benefits
    free_benefits: list["SubscriptionBenefit"] = Relationship(
        sa_relationship_kwargs={
            "primaryjoin": "and_(SubscriptionBenefit.creator_id==AuthorProfile.public_id, "
                           "SubscriptionBenefit.plan_id==None)"
        },
        back_populates="creator"
    )
    
    subscriptions: List["Subscription"] = Relationship(
       back_populates="author"
    ) # subscribing of user

    followers: List["AuthorFollower"] = Relationship(back_populates="author")
    collections: Optional[List["Collection"]] = Relationship(back_populates="author")
    articles: List["Article"] = Relationship(back_populates="author")
    books: List["Book"] = Relationship(back_populates="author")
    posts: List["AuthorPost"] = Relationship(back_populates="author")
    cortex: Optional["Cortex"] = Relationship(back_populates="author")


class AuthorFollower(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    author_public_id: uuid.UUID = Field(foreign_key="authorprofile.public_id")
    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id", nullable=False, index=True
    )  # the follower
    created_at: datetime = Field(default_factory=datetime.utcnow)

    author: "AuthorProfile" = Relationship(back_populates="followers")
