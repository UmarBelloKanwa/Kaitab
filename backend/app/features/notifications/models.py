from sqlmodel import SQLModel, Field, Column, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from typing import Optional, List, Dict, Any
import asyncio
from collections import defaultdict


class Notification(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(nullable=False, index=True)
    title: str = Field(nullable=False)
    message: str = Field(nullable=False)
    payload: Optional[List[Dict[str, Any]]] = Field(
        default=None, sa_column=Column(JSONB)
    )
    created_at: datetime = Field(default_factory=datetime.utcnow)
    read: bool = Field(
        default=False, sa_column=Column(Boolean, nullable=False, default=False)
    )


# payload = [
#     {"type": "tex t", "value": "Your file "},
#     {"type": "link", "text": "report.csv", "url": "/files/42"},
#     {"type": "text", "value": " is ready."}
# ]


# In-memory queue for notifications (simple version)
user_queues = defaultdict(asyncio.Queue)
