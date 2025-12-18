from sqlmodel import SQLModel, Field
from datetime import datetime
import uuid

class RefreshToken(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)

    token: str = Field(index=True, unique=True)
    rotated_to_token: str | None = Field(default=None, index=True)  # Link to new token
    
    user_public_id: uuid.UUID = Field(foreign_key="user.public_id", index=True)

    revoked: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime

    user_agent: str | None = None
    ip_address: str | None = None
