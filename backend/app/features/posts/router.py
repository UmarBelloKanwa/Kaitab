from fastapi import APIRouter, Depends
from fastapi_utils.cbv import cbv
from .schemas import (
    AuthorPostCommentCreate,
    CommentCreate
)
from .service import PostService
from .dependencies import get_db_session
from app.core.auth import get_user
import uuid


post_router = APIRouter()


@cbv(post_router)
class PostsController:
    service: PostService = Depends(get_db_session)

    @post_router.get("/authors/posts")
    async def get_all_authors_posts(self, limit: int = 10, offset: int = 0):
        return await self.service.get_all_authors_posts(limit, offset)
    
    @post_router.get("/{author_handle}/post/{public_id}")
    async def get_author_post(self, author_handle: str, public_id: uuid.UUID):
        return await self.service.get_author_post(author_handle=author_handle, post_public_id=public_id)

    @post_router.post("/author/post/{public_id}/comment")
    async def add_author_post_comment(self, public_id: uuid.UUID, comment: CommentCreate, user= Depends(get_user)):
        new_comment = await self.service.add_author_post_comment(post_public_id=public_id, comment=comment)
        return new_comment

    @post_router.delete("/author-post-comments/{comment_public_id}")
    async def delete_author_post_comment(self, comment_public_id: uuid.UUID):
        return await self.service.remove_author_post_comment(comment_public_id)

    @post_router.get("/{author_handle}/post/{post_public_id}/comments")
    async def list_author_post_comments(self, author_handle: str, post_public_id: uuid.UUID):
        return await self.service.list_author_post_comments(author_handle=author_handle, post_public_id=post_public_id)


    @post_router.post("/author/post/{post_public_id}/like")
    async def like_on_author_post(self, post_public_id: uuid.UUID, user= Depends(get_user)):
        return await self.service.add_like_on_author_post(post_public_id)

    @post_router.delete("/author/post/{post_public_id}/unlike")
    async def unlike_on_author_post(self, post_public_id: uuid.UUID, user= Depends(get_user)):
        return await self.service.remove_like_on_author_post(post_public_id)

    @post_router.get("/{post_public_id}/likes")
    async def likes_on_author_post(self, post_public_id: uuid.UUID):
        return await self.service.amounts_of_likes_on_author_post(post_public_id)

    @post_router.get("/author/{author_handle}/posts")
    async def list_author_posts(
        self, author_handle: str, limit: int = 10, offset: int = 0
    ):
        return await self.service.get_author_posts(author_handle, limit, offset)
