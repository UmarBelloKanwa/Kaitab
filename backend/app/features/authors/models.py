from sqlmodel import SQLModel, Field, Column
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional, List
from pydantic import HttpUrl
from .schemas import SocialLink
import uuid

class AuthorProfile(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: Optional[str] = Field(default=lambda: str(uuid.uuid4()), index=True, unique=True)
    profile_picture: Optional[HttpUrl] = Field(default=None)
    cover_photo: Optional[HttpUrl] = Field(default=None)
    short_bio: Optional[str] = Field(default=None, max_length=200)
    location: Optional[str] = Field(default=None, max_length=100)
    expertise_area: Optional[str] = Field(default=None, max_length=200)
    about_self: Optional[str] = Field(default=None, max_length=1000)
    social_links: Optional[List[SocialLink]] = Field(
        default=None, sa_column=Column(JSONB)
    )

