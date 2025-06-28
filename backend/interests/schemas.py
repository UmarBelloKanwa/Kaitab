from pydantic import BaseModel

class InterestBase(BaseModel):
    name: str

class CategoryBase(InterestBase):
    pass

class Interest(BaseModel):
    id: int
    category_id: int

class AddInterest(BaseModel):
    interests: list[Interest]
  