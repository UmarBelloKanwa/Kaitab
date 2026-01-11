from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Literal
from .constant import Currency


class PlanAmount(BaseModel):
    name: Literal["Monthly", "Annual"]
    price: float
    currency: Currency


    @field_validator("price")
    @classmethod
    def validate_min_price(cls, price, info):
        name = info.data.get("name")

        if name == "Monthly" and price < 29:
            raise ValueError("Monthly plan price must be at least $29")

        if name == "Annual" and price < 290:
            raise ValueError("Annual plan price must be at least $290")

        return price



class Plan(BaseModel):
    benefits: List[str]
    plans: Optional[List[PlanAmount]] = Field(default=None)


class Plans(BaseModel):
    free: Plan
    paid: Plan

class CheckoutSessionRequest(BaseModel):
    author_handle: str
    interval: str
