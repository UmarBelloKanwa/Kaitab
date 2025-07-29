from pydantic import BaseModel


class TopicBase(BaseModel):
    name: str


class CategoryBase(TopicBase):
    pass


class Topic(BaseModel):
    id: int
    category_id: int


class AddTopic(BaseModel):
    topics: list[Topic]
