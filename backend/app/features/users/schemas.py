from pydantic import BaseModel, Field, HttpUrl, field_validator
from datetime import date
from .constants import UserProfession
from ..topics.models import Topic
from typing import Optional, List, Literal
import json


class UserInfo(BaseModel):
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=50,
    )
    birth_date: date
    # profession_ids: list[int]


class SocialLink(BaseModel):
    platform: Literal[
        "twitter",
        "x",
        "facebook",
        "instagram",
        "linkedin",
        "youtube",
        "github",
        "website",
        "tiktok",
        "medium",
    ] = Field(..., max_length=50, description="Name of the social media platform")

    url: HttpUrl = Field(
        ..., max_length=200, description="Full URL to the social profile"
    )

    # Optional display name for custom labeling
    label: Optional[str] = Field(
        None, max_length=50, description="Optional label for display"
    )


class UpdateUserProfile(BaseModel):
    cover_photo_name: Optional[str] = Field(
        default=None, max_length=100, pattern=r".*\.(jpg|jpeg|png|webp)$"
    )
    profile_picture_name: Optional[str] = Field(
        default=None, max_length=100, pattern=r".*\.(jpg|jpeg|png|webp)$"
    )
    short_bio: Optional[str] = Field(default=None, max_length=200)
    location: Optional[str] = Field(default=None, max_length=100)
    expertise_area: Optional[str] = Field(default=None, max_length=200)
    about_self: Optional[str] = Field(default=None, max_length=1000)
    social_links: Optional[List[SocialLink]] = Field(default=None)
    interested_topic_ids: Optional[List[Topic]] = Field(default=None)
    # user_profession: Optional[UserProfession] = Field(default=None)

    # @field_validator("user_profession", mode="before")
    # def validate_user_profession(cls, v):
    #     if v is None:
    #         return v
    #     if isinstance(v, str):
    #         try:
    #             v = UserProfession(v)
    #         except ValueError:
    #             raise ValueError(
    #                 f"user_profession must be one of {[e.value for e in UserProfession]}"
    #             )

    @field_validator("interested_topic_ids", mode="before")
    def validate_interested_topic_ids(cls, v):
        if v is None:
            return v
        if isinstance(v, str):
            try:
                v = json.loads(v)
                v = [Topic(**item) for item in v]
            except:
                raise ValueError("interested_topic_ids must be a valid JSON string")

    @field_validator("social_links", mode="before")
    def validate_social_links(cls, v):
        if v is None:
            return v
        if isinstance(v, str):
            try:
                v = json.loads(v)
                v = [SocialLink(**item) for item in v]
            except:
                raise ValueError("social_links must be a valid JSON string")

        if not isinstance(v, list):
            raise ValueError("social_links must be a list of SocialLink objects")
        return v
