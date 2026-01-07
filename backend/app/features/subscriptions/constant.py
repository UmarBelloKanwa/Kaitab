from enum import Enum
from typing import Literal, Union

class SubscriptionStatus(str, Enum):
    incomplete = "incomplete"
    active = "active"
    past_due = "past_due"
    canceled = "canceled"


class SubscriptionTier(str, Enum):
    basic = "basic"
    premium = "premium"


class SubscriptionPlanType(str, Enum):
    free = "free"
    paid = "paid"

class StripeStatus(str, Enum):
    not_connected = "not_connected"   # never started onboarding
    pending = "pending"
    restricted = "restricted"
    active = "active"


Currency = Union[Literal[
  "USD", 
  "EUR", 
  "GBP",  
  "CAD",
  "AUD",
  "NZD",
  "BRL",
  "MXN",
  "INR",
  "PLN",
]]