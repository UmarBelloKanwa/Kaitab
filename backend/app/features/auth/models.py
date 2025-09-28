from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime, timedelta
import uuid

class OtpBase(SQLModel):
    hashed_otp: str = Field(nullable=False)
    user_uuid: uuid.UUID = Field(default=None, foreign_key="user.public_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    attempts: int = Field(default=0)
    resend_count: int = Field(default=0)
    last_sent_at: datetime = Field(default_factory=datetime.utcnow)
            
    @property
    def is_expired(self) -> bool:
        print("Last Sent", self.last_sent_at)
        return (datetime.utcnow() - self.last_sent_at) > timedelta(minutes=3)
    
    @property
    def can_resend(self) -> bool:
        return (datetime.utcnow() - self.last_sent_at) > timedelta(minutes=3)
    
    def triggered_update(self):
        if self.can_resend:
            self.resend_count += 1
            self.last_sent_at = datetime.utcnow()
            self.updated_at = datetime.utcnow()
    

class SignupOtp(OtpBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

class ResetPasswordOtp(OtpBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)