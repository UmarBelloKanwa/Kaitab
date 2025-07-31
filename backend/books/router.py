from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    Form,
    status,
    HTTPException,
)
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .schemas import BookUploadData, SelectedTopic, BookResponse
from .service import BookService
from .dependencies import get_db_session
from typing import List
import json


book_router = APIRouter()


@cbv(book_router)
class BookController:
    service: BookService = Depends(get_db_session)

    @book_router.post("/publish-book")
    async def publish_book(
        self,
        book_name: str = Form(...),
        description: str = Form(...),
        author: str = Form(...),
        slug: str = Form(...),
        topics: str = Form(...),
        file: UploadFile = File(...),
        cover_photo: UploadFile = File(...),
        main_photo: UploadFile = File(...),
    ):

        try:
            parsed_topics: List[SelectedTopic] = [
                SelectedTopic(**t) for t in json.loads(topics)
            ]
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON for topics")

        book_data = BookUploadData(
            book_name=book_name,
            slug=slug,
            description=description,
            topics=parsed_topics,
            author=author,
            file=file,
            cover_photo=cover_photo,
            main_photo=main_photo,
        )

        book = await self.service.publish_book(book_data)
        if not book:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to publish book.",
            )
        # You can now access text fields and files separately
        response = JSONResponse(
            content={
                "message": "Book published successfully",
                "data": book,
            },
            status_code=status.HTTP_200_OK,
        )

        return response

    @book_router.get("/{bookname}", response_model=BookResponse)
    async def get_book_by_name_slug(self, bookname: str):
        book = await self.service.get_book_by_name_slug(bookname)
        return book
