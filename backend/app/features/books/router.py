from fastapi import APIRouter, Depends, UploadFile, File, Form, status, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .schemas import (
    BookChapterOut,
    BookCommentCreate,
    BookChapterCommentCreate,
    ReactionCreate,
    CommentCreate
)
from .service import BookService
from .dependencies import get_db_session
from typing import List
from app.core.auth import get_user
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
        user= Depends(get_user),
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

  
    @book_router.get("/{slug}", response_model=dict)
    async def get_book_by_name_slug(self, slug: str):
        book = await self.service.get_book_by_name_slug(slug=slug)
        return book
    
    @book_router.get("/chapter/{public_id}")
    async def get_chapter(self, public_id: uuid.UUID, user= Depends(get_user)):
        chapter = await self.service.get_chapter(public_id)
        return chapter
    
    @book_router.get("/{slug}/chapters")
    async def get_book_chapters_endpoint(
        self,
        slug: str,
        limit: int = 10,
        offset: int = 0,
        user= Depends(get_user)
    ):
        return await self.service.get_book_chapters(slug, limit, offset)

    @book_router.post("/follow/{book_public_id}")
    async def follow_book(self, book_public_id: uuid.UUID, user= Depends(get_user)):
        follow = await self.service.follow_book(book_public_id)
        return {"status": "success", "follow": follow}

    @book_router.delete("/unfollow/{book_public_id}")
    async def unfollow_book(self, book_public_id: uuid.UUID, user= Depends(get_user)):
        result = await self.service.unfollow_book(book_public_id)
        return {"status": "success"}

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

    @book_router.post("/chapter/{chapter_public_id}/comment", status_code=status.HTTP_201_CREATED)
    async def post_chapter_comment(self, chapter_public_id: uuid.UUID, comment: CommentCreate, user= Depends(get_user)):
        new_comment = await self.service.post_chapter_comment(comment=comment, chapter_public_id=chapter_public_id)
        return new_comment

    @book_router.get("/chapter/{chapter_public_id}/comments")
    async def list_chapter_comments(self, chapter_public_id: uuid.UUID, user= Depends(get_user)):
        comments = await self.service.list_chapter_comments(chapter_public_id)
        return comments
    
    @book_router.delete("/chapters/comments/{comment_public_id}")
    async def delete_chapter_comment(self, comment_public_id: uuid.UUID):
        return await self.service.remove_chapter_comment(comment_public_id)

    
    @book_router.post("/chapter/{chapter_public_id}/like")
    async def add_like_reaction(self, chapter_public_id: uuid.UUID, user= Depends(get_user)):
        return await self.service.add_like_reaction(chapter_public_id)

    @book_router.delete("/chapter/{chapter_public_id}/unlike")
    async def remove_reaction(self, chapter_public_id: uuid.UUID, user= Depends(get_user)):
        return await self.service.remove_reaction(chapter_public_id)

    @book_router.get("/chapters/{chapter_public_id}/reactions")
    async def list_reactions(self, chapter_public_id: uuid.UUID):
        return await self.service.list_reactions(chapter_public_id)
    
    @book_router.get("/followed-robooks")
    async def followed_robooks(self, limit: int = 10, offset: int = 0):
        return await self.service.get_followed_robooks(limit=limit, offset=offset)
    
    @book_router.get("/robooks")
    async def robooks_to_follow(self, limit: int = 10, offset: int = 0):
        return await self.service.get_robooks_to_follow(limit, offset)