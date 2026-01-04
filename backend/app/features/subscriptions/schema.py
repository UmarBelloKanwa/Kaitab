from pydantic import BaseModel, Field

class CreateConnectAccountReq(BaseModel):
  # name: str = Field(...)
  email: str = Field(...)
  #country: str = Field(...) 