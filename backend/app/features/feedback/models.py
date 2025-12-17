from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field
from .constant import FeedbackStatus, FeedbackType
import uuid


class Feedback(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    
    type: FeedbackType = Field(default=FeedbackType.FEEDBACK, index=True)
    message: str = Field(nullable=False)
    image_url: Optional[str] = Field(default=None)
    
    user_public_id: Optional[uuid.UUID] = Field(default=None, foreign_key="user.public_id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: FeedbackStatus = Field(default=FeedbackStatus.NEW, index=True)