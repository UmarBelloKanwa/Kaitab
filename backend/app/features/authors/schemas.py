from pydantic import BaseModel, Field, HttpUrl, field_validator
from typing import Literal, Optional, List
from datetime import date
from ..cortex.schema import Cortex
import json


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


class UpdateAuthorProfile(BaseModel):
    handle: Optional[str] = Field(
        pattern=r"^[a-z0-9]+(?:[_-][a-z0-9]+)*$",
        min_length=3,
        max_length=30,
    )
    name: Optional[str] = Field(max_length=100, min_length=3)
    birth_date: Optional[date]
    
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
    # interested_topic_ids: Optional[List[Topic]] = Field(default=None)

    # @field_validator("interested_topic_ids", mode="before")
    # def validate_interested_topic_ids(cls, v):
    #     if v is None:
    #         return v
    #     if isinstance(v, str):
    #         try:
    #             v = json.loads(v)
    #             v = [Topic(**item) for item in v]
    #         except:
    #             raise ValueError("interested_topic_ids must be a valid JSON string")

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

class AuthorProfileResponse(BaseModel):
    handle: str
    name: str
    contact: str
    birth_date: Optional[date]
    profile_picture: Optional[str]
    cover_photo: Optional[str]
    short_bio: Optional[str]
    location: Optional[str]
    expertise_area: Optional[str]
    about_self: Optional[str]
    social_links: Optional[List[dict]]

    monetization_enabled: bool

    cortex: Optional[Cortex] = None


    # @field_validator("social_links", mode="before")
    # @classmethod
    # def convert_social_links(cls, value):
    #     if value is None:
    #         return value
    #     return [
    #         SocialLink.model_validate(link) if isinstance(link, dict) else link
    #         for link in value
    #     ]

    class Config:
        from_attributes = True
