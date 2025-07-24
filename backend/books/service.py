from sqlmodel import Session, select
from ..auth.schemas import CurrentUser, UserCookies
from .schemas import BookUploadData
from .models import Book
from ..database import supabase
from uuid import uuid4
from fastapi import UploadFile
from .extract_pdf_data import ExtractDataFromPDF


class BookService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

    async def publish_book(self, book_data: BookUploadData):
        if not book_data.file:
            raise ValueError("Not found uploaded file")

        if not book_data.file.filename:
            raise ValueError("Uploaded file must have a valid filename")

        if not supabase:
            raise ValueError("An internal error occured")

        get_file_extension = lambda filename: (
            filename.split(".")[-1] if "." in filename else ""
        )

        statement = select(Book).where(Book.name == book_data.book_name)
        existing_book = self.session.exec(statement).first()
        if existing_book:
            raise ValueError("Already published a book with this name")

        extractor = ExtractDataFromPDF()
        extracted_data = await extractor.process(file=book_data.file)

        book_extension = book_data.file.filename.split(".")[-1]
        user_id = self.current_user.sub
        book_id = f"{uuid4()}.{book_extension}"
        bucket = supabase.storage.from_("books")
        storage_path = f"{user_id}/{book_id}"

        def upload_to_get_url(path: str, file: UploadFile):
            if not supabase:
                raise ValueError("An internal error occured")

            content = file.file.read()

            res = bucket.upload(
                path=path,
                file=content,
            )

            if not res:
                raise Exception("Upload failed, please try again")

            public_url = supabase.storage.from_("books").get_public_url(path)
            return public_url

        file_ext = get_file_extension(book_data.file.filename)
        file_url = upload_to_get_url(f"{storage_path}/book.{file_ext}", book_data.file)

        cover_ext = get_file_extension(book_data.cover_photo.filename)
        cover_photo_url = upload_to_get_url(
            f"{storage_path}/cover_photo.{cover_ext}", book_data.cover_photo
        )

        main_ext = get_file_extension(book_data.main_photo.filename)
        main_photo_url = upload_to_get_url(
            f"{storage_path}/main_photo.{main_ext}", book_data.main_photo
        )

        # To get the list of other files
        for f in extracted_data.other_files:
            filename = f["filename"]
            bucket.upload(
                path=f"{storage_path}/extracted/{filename}",
                file=f["data"],
                file_options={"content-type": "auto"},
            )

        # Create and save the Book model
        book = Book(
            description=book_data.description,
            file_url=file_url,
            content=extracted_data.extracted_json,
            cover_photo_url=cover_photo_url,
            main_photo_url=main_photo_url,
            name=book_data.book_name,
            author=book_data.author,
            user_id=self.current_user.sub,
        )

        self.session.add(book)
        self.session.commit()
        self.session.refresh(book)

        return book
