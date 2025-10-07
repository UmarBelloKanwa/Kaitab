from sqlmodel import SQLModel, Field, Column
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional, List
from pydantic import HttpUrl
from .schemas import SocialLink
from datetime import date
import uuid


class AuthorProfile(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(default_factory=uuid.uuid4, index=True, unique=True)

    user_public_id: uuid.UUID = Field(
        foreign_key="user.public_id", index=True, unique=True
    )

    name: str = Field(..., max_length=100)
    contact: str = Field(..., max_length=100)
    birth_date: date = Field(...)

    profile_picture: Optional[HttpUrl] = Field(default=None)
    cover_photo: Optional[HttpUrl] = Field(default=None)
    short_bio: Optional[str] = Field(default=None, max_length=200)
    location: Optional[str] = Field(default=None, max_length=100)
    expertise_area: Optional[str] = Field(default=None, max_length=200)
    about_self: Optional[str] = Field(default=None, max_length=1000)
    social_links: Optional[List[SocialLink]] = Field(
        default=None, sa_column=Column(JSONB)
    )
