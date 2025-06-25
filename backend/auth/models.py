from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime, date, timedelta
import uuid

class SignupOtp(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_otp: str = Field(nullable=False)
    user_uuid: uuid.UUID = Field(default=None, foreign_key="user.public_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    attempts: int = Field(default=0)
    resend_count: int = Field(default=0)
    last_sent_at: datetime = Field(default_factory=datetime.utcnow)
    
    @property
    def is_expired(self) -> bool:
        return (datetime.utcnow() - self.last_sent_at) > timedelta(minutes=3)
    
    @property
    def can_resend(self) -> bool:
        return (datetime.utcnow() - self.last_sent_at) > timedelta(minutes=3)
    
    def triggered_update(self):
        if self.can_resend:
            self.resend_count += 1
            self.last_sent_at = datetime.utcnow()
            self.updated_at = datetime.utcnow()

class ForgotPasswordOtp(SignupOtp, SQLModel, table=True):
    pass