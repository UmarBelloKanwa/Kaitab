from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    Form,
    status,
    HTTPException,
    Request,
)
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .schemas import BookUploadData, SelectedTopic
from .service import BookService
from .dependencies import get_db_session
from typing import Optional, List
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

        await self.service.publish_book(book_data)
        # You can now access text fields and files separately
        return {
            "book_name": book_name,
            "description": description,
            "topics": topics,
            "file": file.filename,
            "cover_photo": cover_photo.filename,
            "main_photo": main_photo.filename,
        }
