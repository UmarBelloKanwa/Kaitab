from pydantic import BaseModel, Field
from datetime import date
from ..authors.schemas import AuthorProfileResponse
from typing import Optional

class UserInfo(BaseModel):
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=50,
    )
    birth_date: Optional[date] = Field(default=None)
    # profession_ids: list[int]

class UserProfileResponse(BaseModel):
    name: str
    full_name: str
    contact: str
    # birth_date: date
    public_id: str
    is_author: bool = False
    author: Optional[AuthorProfileResponse] = None

    class Config:
        from_attributes = True