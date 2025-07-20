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
        file_name: str = Form(...),
        description: str = Form(...),
        author: str = Form(...),
        title: str = Form(...),
        file: UploadFile = File(...),
        cover_photo: UploadFile = File(...),
        main_photo: UploadFile = File(...),
    ):
        book_data = BookUploadData(
            file_name=file_name,
            description=description,
            author=author,
            title=title,
            file=file,
            cover_photo=cover_photo,
            main_photo=main_photo,
        )
        self.service.publish_book(book_data)
        # You can now access text fields and files separately
        return {
            "file_name": file_name,
            "description": description,
            "title": title,
            "file": file.filename,
            "cover_photo": cover_photo.filename,
            "main_photo": main_photo.filename,
        }
