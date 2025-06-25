from pydantic import BaseModel, Field
from datetime import date
from .constants import UserRole
from ..interests.schemas import InterestBase

class UserInfo(BaseModel):
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=50,
    )
    birth_date: date
    role: UserRole
    interests: list
