from pydantic import BaseModel, Field, field_validator
from fastapi import UploadFile
from typing import Optional, List, Union, Dict
from uuid import UUID
from datetime import datetime
import os

RESERVED_SLUGS = {
    "auth",
    "public",
    "admin",
    "api",
    "log-in",
    "sign-up",
    "reset-password",
    "publish",
    "profile",
    "settings",
    "dashboard",
    "user-info",
    "user-topics",
    "/",
    "/about",
    "/contact-us",
    "/privacy-policy",
    "/terms-of-service",
}


class SelectedTopic(BaseModel):
    name: str
    topic_id: Optional[Union[str, int]] = Field(None, alias="topicId")
    category: str
    category_id: Optional[Union[str, int]] = Field(None, alias="categoryId")
    is_custom: bool = Field(..., alias="isCustom")

    class Config:
        validate_by_name = True


class BookUploadData(BaseModel):
    book_name: str = Field(..., min_length=3, max_length=100)
    slug: str = Field(
        ...,
        min_length=5,
        max_length=50,
        pattern=r"^[a-zA-Z0-9._]+$",
        description="Slug must be 5-50 characters long and contain only letters, numbers, dot or underscore.",
    )
    description: str = Field(..., min_length=10, max_length=1000)
    author: str = Field(..., min_length=3, max_length=100)
    topics: List[SelectedTopic] = Field(...)
    file: UploadFile = Field(...)
    cover_photo: UploadFile = Field(...)
    main_photo: UploadFile = Field(...)

    @field_validator("slug")
    def validate_slug(cls, v):
        if " " in v:
            raise ValueError("Slug must not contain spaces")
        if v.lower() in RESERVED_SLUGS:
            raise ValueError(f"The slug '{v}' is reserved and cannot be used.")
        return v

    @field_validator("file")
    def validate_file(cls, upload_file: UploadFile) -> UploadFile:
        filename = upload_file.filename or ""
        ext = os.path.splitext(filename)[-1].lower()
        if ext != ".pdf":
            raise ValueError("Uploaded file must be a PDF (.pdf).")
        return upload_file

    @field_validator("cover_photo", "main_photo")
    def validate_images(cls, upload_file: UploadFile) -> UploadFile:
        filename = upload_file.filename or ""
        ext = os.path.splitext(filename)[-1].lower()
        if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
            raise ValueError("Image must be in jpg, jpeg, png, or webp format.")
        return upload_file


class TopicResponse(BaseModel):
    name: str
    category: str

    class Config:
        from_attributes = True


class BookResponse(BaseModel):
    slug: str
    public_id: UUID
    author: str
    content: Dict
    file_url: str
    cover_photo_url: str
    main_photo_url: str
    name: str
    topics: list[TopicResponse]
    description: str | None
    custom_topics: List[TopicResponse]
    uploaded_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
