from pydantic import BaseModel, Field
from datetime import date
from .constants import UserProfession

class UserInfo(BaseModel):
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=50,
    )
    birth_date: date
    profession_ids: list[int]