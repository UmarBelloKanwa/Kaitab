from fastapi import APIRouter, Depends
from fastapi_utils.cbv import cbv
from .schemas import (
    BookPostCommentCreate,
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

    @post_router.get("/books/posts")
    async def get_all_books_posts(self, limit: int = 10, offset: int = 0):
        return await self.service.get_all_books_posts(limit, offset)
    
    @post_router.get("/{book_slug}/post/{public_id}")
    async def get_book_post(self, book_slug: str, public_id: uuid.UUID):
        return await self.service.get_book_post(book_slug=book_slug, post_public_id=public_id)

    @post_router.post("/book/post/{public_id}/comment")
    async def add_book_post_comment(self, public_id: uuid.UUID, comment: CommentCreate, user= Depends(get_user)):
        new_comment = await self.service.add_book_post_comment(post_public_id=public_id, comment=comment)
        return new_comment

    @post_router.delete("/book-post-comments/{comment_public_id}")
    async def delete_book_post_comment(self, comment_public_id: uuid.UUID):
        return await self.service.remove_book_post_comment(comment_public_id)

    @post_router.get("/{book_slug}/post/{post_public_id}/comments")
    async def list_book_post_comments(self, book_slug: str, post_public_id: uuid.UUID):
        return await self.service.list_book_post_comments(book_slug=book_slug, post_public_id=post_public_id)


    @post_router.post("/book/post/{post_public_id}/like")
    async def like_on_book_post(self, post_public_id: uuid.UUID, user= Depends(get_user)):
        return await self.service.add_like_on_book_post(post_public_id)

    @post_router.delete("/book/post/{post_public_id}/unlike")
    async def unlike_on_book_post(self, post_public_id: uuid.UUID, user= Depends(get_user)):
        return await self.service.remove_like_on_book_post(post_public_id)

    @post_router.get("/{post_public_id}/likes")
    async def likes_on_book_post(self, post_public_id: uuid.UUID):
        return await self.service.amounts_of_likes_on_book_post(post_public_id)

    @post_router.get("/book/{book_slug}/posts")
    async def list_book_posts(
        self, book_slug: str, limit: int = 10, offset: int = 0
    ):
        return await self.service.get_book_posts(book_slug, limit, offset)
