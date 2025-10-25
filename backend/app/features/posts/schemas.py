from pydantic import BaseModel, Field
from uuid import UUID


class BookPostCommentCreate(BaseModel):
    post_public_id: UUID
    comment_text: str = Field(..., max_length=1500)



class CommentCreate(BaseModel):
    comment_text: str = Field(..., max_length=1500)
