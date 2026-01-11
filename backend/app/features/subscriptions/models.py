from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, TYPE_CHECKING, List

from .constant import (
    SubscriptionStatus,
    SubscriptionTier,
    SubscriptionPlanType,
)

if TYPE_CHECKING:
    from ..authors.models import AuthorProfile

# Flow:
# 1. Creator connects Stripe → AuthorProfile.stripe_account_id
# 2. Creator sets plan → SubscriptionPlan row linked to creator_id
# 3. Platform creates Stripe Price in creator’s Stripe account
# 4. User subscribes → create Subscription row + Stripe subscription

# Creator (AuthorProfile)
#  └── SubscriptionPlan(s)
#       ├─ price
#       ├─ interval
#       └─ benefits
#           └─ SubscriptionBenefit(s)
#  └── stripe_account_id
#       └─ payout destination

# User
#  └── subscribes → Subscription
#       ├─ plan_id → SubscriptionPlan
#       ├─ stripe_customer_id
#       └─ stripe_subscription_id


class SubscriptionPlan(SQLModel, table=True): # of author
    id: Optional[int] = Field(default=None, primary_key=True)

    name: str  # "Monthly", "Annual"
    price: float # Price
    currency: str = Field(default="USD", max_length=3)  # ISO currency code
    interval: str  # "monthly", "annual"

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    benefits: List["SubscriptionBenefit"] = Relationship(
        back_populates="plan"
    )

    subscriptions: List["Subscription"] = Relationship(
        back_populates="plan"
    )
    creator_id: UUID = Field(
        foreign_key="authorprofile.public_id",
        index=True,
        nullable=False
    )
    creator: Optional["AuthorProfile"] = Relationship(back_populates="plans")


class SubscriptionBenefit(SQLModel, table=True): # of subscription plan
    id: Optional[int] = Field(default=None, primary_key=True)

    plan_id: Optional[int] = Field(
        foreign_key="subscriptionplan.id",
        nullable=True,
        index=True,
    )

    creator_id: UUID = Field(
        foreign_key="authorprofile.public_id",
        nullable=False,
        index=True,
    )
    
    description: str
    is_paid: bool

    created_at: datetime = Field(default_factory=datetime.utcnow)

    plan: Optional["SubscriptionPlan"] = Relationship(
        back_populates="benefits"
    )
    creator: "AuthorProfile" = Relationship(back_populates="benefits")


class Subscription(SQLModel, table=True): # where users subscribe to creators
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    user_id: UUID = Field(
        foreign_key="user.public_id",
        index=True,
        nullable=False,
    )

    creator_id: UUID = Field(
        foreign_key="authorprofile.public_id",
        index=True,
        nullable=False,
    )

    # FIX: explicit foreign key
    plan_id: Optional[int] = Field(
        default=None,
        foreign_key="subscriptionplan.id",
        index=True,
    )

    status: SubscriptionStatus = Field(
        default=SubscriptionStatus.incomplete,
        nullable=False,
        index=True,
    )

    # Enum metadata (NOT relationship)
    plan_type: Optional[SubscriptionPlanType] = Field(default=None)
    tier: Optional[SubscriptionTier] = Field(default=None)

    started_at: Optional[datetime] = Field(default=None)
    ends_at: Optional[datetime] = Field(default=None)

    # Stripe
    stripe_subscription_id: Optional[str] = Field(index=True)
    stripe_customer_id: Optional[str] = Field(index=True)

    # Relationships
    author: Optional["AuthorProfile"] = Relationship(
        back_populates="subscriptions"
    )

    plan: Optional["SubscriptionPlan"] = Relationship(
        back_populates="subscriptions"
    )

    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow},
    )

class CreatorProduct(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    creator_id: UUID = Field(foreign_key="authorprofile.public_id", index=True)
    stripe_product_id: str = Field(..., unique=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    prices: List["CreatorPrice"] = Relationship(back_populates="product")

class CreatorPrice(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(foreign_key="creatorproduct.id", index=True)
    subscription_plan_id: int = Field(foreign_key="subscriptionplan.id", index=True)  # <-- new
    stripe_price_id: str = Field(..., unique=True)
    interval: str = Field(..., index=True)  # "month" or "year"
    amount: int = Field(...)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    product: "CreatorProduct" = Relationship(back_populates="prices")
