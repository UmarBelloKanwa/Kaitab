from pydantic import BaseModel
from datetime import datetime


class NotificationOut(BaseModel):
    id: int
    title: str
    message: str
    payload: list[dict]
    time: datetime
    read: bool
    avatar: str

    class Config:
        orm_mode = True


class NotificationReadResponse(BaseModel):
    success: bool
    id: int
