from pydantic import BaseModel

class InterestBase(BaseModel):
    name: str

class CategoryBase(InterestBase):
    pass
