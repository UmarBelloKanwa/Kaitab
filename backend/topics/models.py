from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from ..users.models import User
    from ..books.models import Book


class BookTopicLink(SQLModel, table=True):
    book_id: int = Field(foreign_key="book.id", primary_key=True)
    topic_id: int = Field(foreign_key="topic.id", primary_key=True)


class UserTopicLink(SQLModel, table=True):
    user_id: int | None = Field(foreign_key="user.id", primary_key=True)
    topic_id: int = Field(foreign_key="topic.id", primary_key=True)


class Topic(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    category_id: Optional[int] = Field(default=None, foreign_key="category.id")

    category: Optional["Category"] = Relationship(back_populates="topics")
    users: List["User"] = Relationship(
        back_populates="topics", link_model=UserTopicLink
    )
    books: List["Book"] = Relationship(
        back_populates="topics", link_model=BookTopicLink
    )


class Category(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str

    topics: List[Topic] = Relationship(back_populates="category")
