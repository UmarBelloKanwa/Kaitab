from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime, date, timedelta
from ..topics.models import Topic, UserTopicLink
from ..auth.constants import IsProfileCompleted
import uuid


class UserProfessionLink(SQLModel, table=True):
    user_id: int = Field(foreign_key="user.id", primary_key=True)
    profession_id: int = Field(foreign_key="profession.id", primary_key=True)


class Profession(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    users: List["User"] = Relationship(
        back_populates="professions", link_model=UserProfessionLink
    )


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(
        default_factory=uuid.uuid4, index=True, unique=True, nullable=False
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow
    )  # update updated_at manually on every update.
    is_verified: bool = Field(default=False, nullable=False)

    contact: str = Field(index=True, unique=True, nullable=False)  # email or phone
    hashed_password: str = Field(nullable=False)

    full_name: Optional[str] = Field(default=None, max_length=100)
    birth_date: Optional[date] = Field(default=None)
    professions: List["Profession"] = Relationship(
        back_populates="users", link_model=UserProfessionLink
    )
    topics: List[Topic] = Relationship(back_populates="users", link_model=UserTopicLink)

    @property
    def contact_type(self) -> str:
        return "email" if "@" in self.contact else "phone"

    @property
    def is_profile_complete(self) -> IsProfileCompleted:
        if not self.is_verified:
            return "false"
        if not all([self.full_name, self.birth_date, self.professions]):
            return "false"
        if not self.topics:
            return "yet"
        return "true"
