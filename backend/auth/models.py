from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime, date, timedelta
import uuid

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    public_id: uuid.UUID = Field(default_factory=uuid.uuid4, index=True, unique=True, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow) # update updated_at manually on every update.
    is_verified: bool = Field(default=False, nullable=False)
    
    contact: str = Field(index=True, unique=True, nullable=False)  # email or phone
    hashed_password: str = Field(nullable=False)
    full_name: Optional[str] = Field(default=None, max_length=100)
    birth_date: Optional[date] = Field(default=None)
    role: str = Field(default=False, nullable=False)
    
    @property
    def contact_type(self) -> str:
        return "email" if "@" in self.contact else "phone"
    
    @property
    def is_profile_complete(self) -> bool:
        return all([self.full_name, self.birth_date, self.role]) if self.is_verified else False
    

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
    