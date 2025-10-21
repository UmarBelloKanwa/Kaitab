from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Union, Dict
from .constants import RESERVED_SLUGS
from uuid import UUID
from datetime import datetime
from .constants import ReactionType


class SelectedTopic(BaseModel):
    name: str
    topic_id: Optional[Union[str, int]] = Field(None, alias="topicId")
    category: str
    category_id: Optional[Union[str, int]] = Field(None, alias="categoryId")
    is_custom: bool = Field(..., alias="isCustom")

    class Config:
        validate_by_name = True


class UploadedFiles(BaseModel):
    pdf_file: bytes
    cover_photo: bytes
    main_photo: bytes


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
    file_name: str = Field(pattern=r".*\.pdf$")
    cover_photo_name: str = Field(
        pattern=r".*\.(jpg|jpeg|png|webp)$",
        description="File name must end with .jpg, .jpeg, .png, or .webp",
    )
    main_photo_name: str = Field(
        pattern=r".*\.(jpg|jpeg|png|webp)$",
        description="File name must end with .jpg, .jpeg, .png, or .webp",
    )

    @field_validator("slug")
    def validate_slug(cls, v):
        if " " in v:
            raise ValueError("Slug must not contain spaces")
        if v.lower() in RESERVED_SLUGS:
            raise ValueError(f"The slug '{v}' is reserved and cannot be used.")
        return v

    @field_validator("file_name", "cover_photo_name", "main_photo_name")
    def must_have_name(cls, v):
        if not v:
            raise ValueError("File must have a name")
        return v


class BookChapterCommentOut(BaseModel):
    public_id: UUID
    user_public_id: UUID
    comment_text: str
    created_at: datetime

    class Config:
        from_attributes = True


class BookChapterReactionOut(BaseModel):
    user_public_id: UUID
    reaction_type: str
    created_at: datetime

    class Config:
        from_attributes = True


class BookChapterOut(BaseModel):
    public_id: UUID
    title: str
    content: Dict
    created_at: datetime
    updated_at: datetime
    comments: List[BookChapterCommentOut] = []
    reactions: List[BookChapterReactionOut] = []

    class Config:
        from_attributes = True


# class TopicResponse(BaseModel):
#     name: str
#     category: str

#     class Config:
#         from_attributes = True


# class BookResponse(BaseModel):
#     slug: str
#     public_id: UUID
#     author: str
#     content: Dict
#     file_url: str
#     cover_photo_url: str
#     main_photo_url: str
#     name: str
#     topics: list[TopicResponse]
#     description: str | None
#     custom_topics: List[TopicResponse]
#     uploaded_at: datetime
#     updated_at: datetime

#     class Config:
#         from_attributes = True


# class ElementType(str, Enum):
#     TEXT = "text"
#     IMAGE = "image"
#     TABLE = "table"
#     LIST = "list"


# class ContentRole(str, Enum):
#     aside = "aside"
#     figure = "figure"
#     footnote = "footnote"
#     h1 = "h1"
#     h2 = "h2"
#     h3 = "h3"
#     h4 = "h4"
#     h5 = "h5"
#     h6 = "h6"
#     list = "list"
#     paragraph = "p"
#     reference = "link"
#     section = "section"
#     style_span = "styleSpan"
#     sub = "sub"
#     table = "table"


# class Element(BaseModel):
#     id: int
#     type: ElementType
#     contentRole: ContentRole
#     style: dict = Field(default_factory=dict)


# class Text(Element):
#     text: str


# class Table(Element):
#     headers: List[str] = Field(default_factory=list)
#     rows: List[List[str]] = Field(default_factory=list)


# class ListEl(Element):
#     items: list = Field(default_factory=list)


# class Figure(Element):
#     src: str


# class Section(BaseModel):
#     id: int
#     title: str
#     elements: List[Union[Text, Table, ListEl, Figure]]


# class Chapter(BaseModel):
#     id: int
#     title: str
#     page_number: int
#     pages_count: int
#     sections: List[Section]  # Each section has a title and content


# class BookMetadata(BaseModel):
#     title: str
#     language: str
#     totalChapters: int
#     totalPages: int
#     version: str  # Use str if version is "2.0" not 2.0


# class StructuredBook(BaseModel):
#     metadata: BookMetadata
#     chapters: List[Chapter]


book_response_schema = {
    "required": [
        "metadata",
        "chapters",
    ],
    "properties": {
        "metadata": {
            "type": "OBJECT",
            "properties": {
                "title": {"type": "STRING"},
                "language": {"type": "STRING"},
                "totalChapters": {"type": "INTEGER"},
                "totalPages": {"type": "INTEGER"},
                "version": {"type": "STRING"},
            },
            "required": [
                "title",
                "language",
                "totalChapters",
                "totalPages",
                "version",
            ],
        },
        "chapters": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "id": {"type": "INTEGER"},
                    "title": {"type": "STRING"},
                    "pageNumber": {"type": "INTEGER"},
                    "pagesCount": {"type": "INTEGER"},
                    "sections": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "id": {"type": "STRING"},
                                "title": {"type": "STRING"},
                                "elements": {
                                    "type": "ARRAY",
                                    "items": {
                                        "type": "OBJECT",
                                        "properties": {
                                            "type": {
                                                "type": "STRING",
                                                "enum": [
                                                    "head",
                                                    "text",
                                                    "table",
                                                    "list",
                                                    "image",
                                                ],
                                            },
                                            "text": {
                                                "type": "STRING",
                                                "minLength": 1,  # forces non-empty strings
                                            },
                                            "contentRole": {
                                                "type": "STRING",
                                                "enum": [
                                                    "paragraph",
                                                    "aside",
                                                    "figure",
                                                    "footnote",
                                                    "h1",
                                                    "h2",
                                                    "h3",
                                                    "h4",
                                                    "h5",
                                                    "h6",
                                                    "list",
                                                    "section",
                                                ],
                                            },
                                            "rows": {
                                                "type": "ARRAY",
                                                "items": {
                                                    "type": "ARRAY",
                                                    "items": {"type": "STRING"},
                                                },
                                            },
                                            "items": {
                                                "type": "ARRAY",
                                                "items": {"type": "STRING"},
                                            },
                                            "src": {"type": "STRING"},
                                            "alt": {"type": "STRING"},
                                            "style": {
                                                "type": "OBJECT",
                                                "properties": {
                                                    "width": {"type": "STRING"},
                                                    "height": {"type": "STRING"},
                                                    "color": {"type": "STRING"},
                                                    "fontSize": {"type": "STRING"},
                                                    "fontWeight": {"type": "STRING"},
                                                    # "fontStyle": {"type": "STRING"},
                                                    # "textDecoration": {
                                                    #     "type": "STRING"
                                                    # },
                                                    # "textAlign": {"type": "STRING"},
                                                    # "lineHeight": {"type": "STRING"},
                                                    # "margin": {"type": "STRING"},
                                                    # "padding": {"type": "STRING"},
                                                    # "border": {"type": "STRING"},
                                                    # "display": {"type": "STRING"},
                                                    # "position": {"type": "STRING"},
                                                    # "top": {"type": "STRING"},
                                                    # "left": {"type": "STRING"},
                                                    # "right": {"type": "STRING"},
                                                    # "bottom": {"type": "STRING"},
                                                    # "zIndex": {"type": "NUMBER"},
                                                },
                                                "required": [
                                                    "width",
                                                    "height",
                                                    "color",
                                                    "fontSize",
                                                    "fontWeight",
                                                    # "fontStyle",
                                                    # "textDecoration",
                                                    # "textAlign",
                                                    # "lineHeight",
                                                    # "margin",
                                                    # "padding",
                                                    # "border",
                                                    # "display",
                                                    # "position",
                                                    # "top",
                                                    # "left",
                                                    # "right",
                                                    # "bottom",
                                                    # "zIndex",
                                                ],
                                            },
                                        },
                                        "required": [
                                            "type",
                                            "contentRole",
                                            "style",
                                            "text",
                                        ],
                                    },
                                },
                            },
                            "required": ["id", "title", "elements"],
                        },
                    },
                },
                "required": [
                    "id",
                    "title",
                    "pageNumber",
                    "pagesCount",
                    "sections",
                ],
            },
        },
    },
    "type": "OBJECT",
}

class BookMetadata(BaseModel):
    title: str
    language: str
    totalChapters: int
    totalPages: int
    version: str

class BookCommentCreate(BaseModel):
    book_public_id: UUID
    # user_id: str from cookie/session
    comment_text: str = Field(..., max_length=1500)


class BookChapterCommentCreate(BookCommentCreate):
    chapter_public_id: UUID


class ReactionCreate(BaseModel):
    chapter_public_id: UUID
    type: ReactionType