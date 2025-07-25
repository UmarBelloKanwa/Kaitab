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
from .schemas import BookUploadData
from .service import BookService
from .dependencies import get_db_session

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
        topic: str = Form(...),
        file: UploadFile = File(...),
        cover_photo: UploadFile = File(...),
        main_photo: UploadFile = File(...),
    ):
        book_data = BookUploadData(
            book_name=book_name,
            description=description,
            topic=topic,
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
            "topic": topic,
            "file": file.filename,
            "cover_photo": cover_photo.filename,
            "main_photo": main_photo.filename,
        }
