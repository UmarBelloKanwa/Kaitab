from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, date, timedelta
import uuid


class Book(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow
    )  # update updated_at manually on every update.
    author: str
    uploaded_by: str

    title: str
    file_path: str
    cover_photo_link: str
    main_photo_ink: str
    file_name: str = Field(default=None, max_length=100)
    description: str = Field(default=None)


class BookText(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    book_id: int = Field(foreign_key="book.id")
    raw_text: str
    extracted_at: datetime = Field(default_factory=datetime.utcnow)


class BookElement(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    book_id: int = Field(foreign_key="book.id")
    type: str
    text: Optional[str] = None
    page_number: Optional[int] = 0
    order_in_document: int

    image_url: Optional[str] = None
    link_url: Optional[str] = None
    table_data: Optional[str] = None
    metadata_json: Optional[str] = None
