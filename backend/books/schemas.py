from pydantic import BaseModel, Field, field_validator
from fastapi import UploadFile
from typing import Optional, List, Union, Dict, Literal
from uuid import UUID
from datetime import datetime
from enum import Enum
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


class ElementType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    TABLE = "table"
    LIST = "list"


class ContentRole(str, Enum):
    aside = "aside"
    figure = "figure"
    footnote = "footnote"
    h1 = "h1"
    h2 = "h2"
    h3 = "h3"
    h4 = "h4"
    h5 = "h5"
    h6 = "h6"
    list = "list"
    paragraph = "p"
    reference = "link"
    section = "section"
    style_span = "styleSpan"
    sub = "sub"
    table = "table"


class Element(BaseModel):
    id: int
    type: ElementType
    contentRole: ContentRole
    style: dict = Field(default_factory=dict)


class Text(Element):
    text: str


class Table(Element):
    headers: List[str] = Field(default_factory=list)
    rows: List[List[str]] = Field(default_factory=list)


class ListEl(Element):
    items: list = Field(default_factory=list)

class Figure(Element):
    src: str


class Section(BaseModel):
    id: int
    title: str
    elements: List[Union[Text, Table, ListEl, Figure]]

class Chapter(BaseModel):
    id: int
    title: str
    page_number: int
    pages_count: int
    sections: List[Section]  # Each section has a title and content


class BookMetadata(BaseModel):
    title: str
    language: str
    totalChapters: int
    totalPages: int
    version: str  # Use str if version is "2.0" not 2.0


class StructuredBook(BaseModel):
    metadata: BookMetadata
    chapters: List[Chapter]
