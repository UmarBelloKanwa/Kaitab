from typing import Optional, TYPE_CHECKING
from datetime import datetime
from uuid import UUID, uuid4
from sqlmodel import Relationship, SQLModel, Field
from .constant import SubscriptionStatus, SubscriptionTier, SubscriptionPlan

if TYPE_CHECKING:
    from ..authors.models import AuthorProfile

class Subscription(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    user_id: UUID = Field(
        foreign_key="user.public_id",
        index=True, 
        nullable=False
    )
    creator_id: UUID = Field(
        foreign_key="authorprofile.public_id",
        index=True, 
        nullable=False
    )

    status: SubscriptionStatus = Field(
        default=SubscriptionStatus.incomplete,
        nullable=False,
        index=True
    )

    plan: Optional[SubscriptionPlan] = Field(default=SubscriptionPlan.free)
    tier: Optional[SubscriptionTier] = Field(default=None)

    started_at: Optional[datetime] = Field(default=None)
    ends_at: Optional[datetime] = Field(default=None)

    # Stripe (CRITICAL)
    stripe_subscription_id: Optional[str] = Field(index=True)
    stripe_customer_id: Optional[str] = Field(index=True)

    author: Optional["AuthorProfile"] = Relationship(
        back_populates="subscriptions"
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        nullable=False
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={"onupdate": datetime.utcnow}
    )
