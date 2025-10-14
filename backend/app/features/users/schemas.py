from pydantic import BaseModel, Field
from datetime import date

class UserInfo(BaseModel):
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=50,
    )
    birth_date: date
    # profession_ids: list[int]

class UserProfileResponse(BaseModel):
    full_name: str
    contact: str
    birth_date: date
    public_id: str

    class Config:
        from_attributes = True