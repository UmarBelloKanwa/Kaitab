from fastapi import APIRouter, Depends, UploadFile, File, Form, status, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .schemas import (
    BookChapterOut,
    BookCommentCreate,
    BookChapterCommentCreate,
    ReactionCreate,
    BookPostCommentCreate,
)
from .service import BookService
from .dependencies import get_db_session
from typing import List
import uuid


book_router = APIRouter()


@cbv(book_router)
class BookController:
    service: BookService = Depends(get_db_session)

    @book_router.post("/publish-book")
    async def publish_book(
        self,
        background_tasks: BackgroundTasks,
        book_name: str = Form(...),
        description: str = Form(...),
        author: str = Form(...),
        slug: str = Form(...),
        topics: str = Form(...),
        file: UploadFile = File(...),
        cover_photo: UploadFile = File(...),
        main_photo: UploadFile = File(...),
    ):
        await self.service.check_then_publish(
            background_tasks,
            book_name,
            description,
            author,
            slug,
            topics,
            file,
            cover_photo,
            main_photo,
        )

        return JSONResponse(
            content={
                "message": "Your book is on processed, wait for few minutes to receive notification"
            },
            status_code=status.HTTP_200_OK,
        )

    @book_router.get("/books-posts")
    async def get_all_books_posts(self, limit: int = 10, offset: int = 0):
        return await self.service.get_all_books_posts(limit, offset)

    @book_router.get("/search")
    async def search_books(self, query: str, limit: int = 10, offset: int = 0):
        return await self.service.search_books(query, limit, offset)

    @book_router.get("/{bookname}", response_model=dict)
    async def get_book_by_name_slug(self, bookname: str):
        book = await self.service.get_book_by_name_slug(bookname)
        return book

    @book_router.get("/{slug}/chapters", response_model=List[BookChapterOut])
    async def get_book_chapters_endpoint(
        self,
        slug: str,
        limit: int = 10,
        offset: int = 0,
    ):
        return await self.service.get_book_chapters(slug, limit, offset)

    @book_router.post("/follow/{book_public_id}")
    async def follow_book(self, book_public_id: uuid.UUID):
        follow = await self.service.follow_book(book_public_id)
        return {"status": "success", "follow": follow}

    @book_router.delete("/unfollow/{book_public_id}")
    async def unfollow_book(self, book_public_id: uuid.UUID):
        result = await self.service.unfollow_book(book_public_id)
        return {"status": "success", **result}

    @book_router.get("/{book_public_id}/followers")
    async def get_followers(self, book_public_id: uuid.UUID):
        followers = await self.service.get_followers(book_public_id)
        return {"followers": followers, "count": len(followers)}

    @book_router.post("/book-comment", status_code=status.HTTP_201_CREATED)
    async def post_book_comment(self, comment: BookCommentCreate):
        new_comment = await self.service.post_book_comment(comment)
        return new_comment

    @book_router.delete("/book-comments/{comment_public_id}")
    async def book_comment(self, comment_public_id: uuid.UUID):
        return await self.service.remove_book_comment(comment_public_id)

    @book_router.get("/{book_public_id}/book-comments")
    async def list_book_comments(self, book_public_id: uuid.UUID):
        comments = await self.service.list_book_comments(book_public_id)
        return {"comments": comments, "count": len(comments)}

    @book_router.post("/chapter-comment", status_code=status.HTTP_201_CREATED)
    async def post_chapter_comment(self, comment: BookChapterCommentCreate):
        new_comment = await self.service.post_chapter_comment(comment)
        return new_comment

    @book_router.delete("/chapters/comments/{comment_public_id}")
    async def delete_chapter_comment(self, comment_public_id: uuid.UUID):
        return await self.service.remove_chapter_comment(comment_public_id)

    @book_router.get("/{chapter_public_id}/chapter-comments")
    async def list_chapter_comments(self, chapter_public_id: uuid.UUID):
        comments = await self.service.list_chapter_comments(chapter_public_id)
        return {"comments": comments, "count": len(comments)}

    @book_router.post("/chapter-reaction")
    async def add_update_reaction(self, reaction: ReactionCreate):
        return await self.service.add_or_update_reaction(reaction)

    @book_router.delete("/remove-reactions/{chapter_public_id}")
    async def remove_reaction(self, chapter_public_id: uuid.UUID):
        return await self.service.remove_reaction(chapter_public_id)

    @book_router.get("/chapters/{chapter_public_id}/reactions")
    async def list_reactions(self, chapter_public_id: uuid.UUID):
        return await self.service.list_reactions(chapter_public_id)

    @book_router.post("/book-post-comment")
    async def add_book_post_comment(self, comment: BookPostCommentCreate):
        new_comment = await self.service.add_book_post_comment(comment)
        return new_comment

    @book_router.delete("/book-post-comments/{comment_public_id}")
    async def delete_book_post_comment(self, comment_public_id: uuid.UUID):
        return await self.service.remove_book_post_comment(comment_public_id)

    @book_router.get("/{post_public_id}/book-post-comments")
    async def list_book_post_comments(self, post_public_id: uuid.UUID):
        return await self.service.list_book_post_comments(post_public_id)

    @book_router.post("/like-book-post/{post_public_id}")
    async def like_on_book_post(self, post_public_id: uuid.UUID):
        return await self.service.add_like_on_book_post(post_public_id)

    @book_router.delete("/unlike-book-post/{post_public_id}")
    async def unlike_on_book_post(self, post_public_id: uuid.UUID):
        return await self.service.remove_like_on_book_post(post_public_id)

    @book_router.get("/{post_public_id}/likes")
    async def likes_on_book_post(self, post_public_id: uuid.UUID):
        return await self.service.amounts_of_likes_on_book_post(post_public_id)

    @book_router.get("/{book_public_id}/posts")
    async def list_book_posts(
        self, book_public_id: uuid.UUID, limit: int = 10, offset: int = 0
    ):
        return await self.service.get_book_posts(book_public_id, limit, offset)
