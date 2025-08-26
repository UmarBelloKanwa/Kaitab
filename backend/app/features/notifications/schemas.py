from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Union


class NotificationReadResponse(BaseModel):
    success: bool
    id: int


class NotificationPayloadText(BaseModel):
    type: str
    value: str


class NotificationPayloadLink(BaseModel):
    type: str
    text: str
    url: str


NotificationPayload = Union[NotificationPayloadText, NotificationPayloadLink]


class NotificationRead(BaseModel):
    id: int | str
    title: str
    message: str
    payload: Optional[List[NotificationPayload]] = []  # <-- now accepts objects
    created_at: datetime
    avatar: Optional[str] = None
    read: bool

    class Config:
        from_attributes = True
