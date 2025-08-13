from fastapi import APIRouter, Depends, UploadFile, File, Form, status, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi_utils.cbv import cbv
from .schemas import BookResponse
from .service import BookService
from .dependencies import get_db_session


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

    @book_router.get("/{bookname}", response_model=BookResponse)
    async def get_book_by_name_slug(self, bookname: str):
        book = await self.service.get_book_by_name_slug(bookname)
        return book
