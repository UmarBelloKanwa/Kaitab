from sqlmodel import Session, select, col
from ..auth.schemas import CurrentUser, UserCookies
from .schemas import BookUploadData
from .models import Book
from ..database import supabase
from uuid import uuid4
from fastapi import UploadFile
from ..topics.models import Topic
from typing import List
from ..exceptions import BaseAppException
from sqlalchemy.orm import selectinload
from .book_to_json import clean_book_json_data


class BookService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

    # async def publish_book(self, book_data: BookUploadData):
    #     if not book_data.file:
    #         raise BaseAppException(
    #             message="Not found uploaded file",
    #             errors=[
    #                 {
    #                     "field": "pdfFile",
    #                     "message": "Not found uploaded file",
    #                 }
    #             ],
    #         )

    #     if not book_data.file.filename:
    #         raise BaseAppException(
    #             message="Uploaded file must have a valid filename",
    #             errors=[
    #                 {
    #                     "field": "pdfFile",
    #                     "message": "Uploaded file must have a valid filename",
    #                 }
    #             ],
    #         )

    #     if not supabase:
    #         print("Supabase checking", supabase)
    #         raise ValueError("An internal error occured")

    #     existed_slug = select(Book).where(Book.slug == book_data.slug)
    #     existed_slug = self.session.exec(existed_slug).first()
    #     if existed_slug:
    #         raise BaseAppException(
    #             message="Slug already exists, please choose another one",
    #             errors=[
    #                 {
    #                     "field": "slug",
    #                     "message": "Slug already exists, please choose another one",
    #                 }
    #             ],
    #         )

    #     get_file_extension = lambda filename: (
    #         filename.split(".")[-1] if "." in filename else ""
    #     )

    #     # Books are not unique by name, so we don't check for existing books by name.
    #     # statement = select(Book).where(Book.name == book_data.book_name)
    #     # existing_book = self.session.exec(statement).first()
    #     # if existing_book:
    #     #     raise ValueError("Already published a book with this name")

    #     extractor = ExtractDataFromPDF()
    #     extracted_data = await extractor.process(file=book_data.file)

    #     book_extension = book_data.file.filename.split(".")[-1]
    #     user_id = self.current_user.sub
    #     book_id = f"{uuid4()}.{book_extension}"
    #     bucket = supabase.storage.from_("books")
    #     storage_path = f"{user_id}/{book_id}"

    #     def upload_to_get_url(path: str, file: UploadFile):
    #         if not supabase:
    #             raise ValueError("An internal error occured")

    #         content = file.file.read()

    #         res = bucket.upload(
    #             path=path,
    #             file=content,
    #         )

    #         if not res:
    #             raise Exception("Upload failed, please try again")

    #         public_url = supabase.storage.from_("books").get_public_url(path)
    #         return public_url

    #     file_ext = get_file_extension(book_data.file.filename)
    #     file_url = upload_to_get_url(f"{storage_path}/book.{file_ext}", book_data.file)

    #     cover_ext = get_file_extension(book_data.cover_photo.filename)
    #     cover_photo_url = upload_to_get_url(
    #         f"{storage_path}/cover_photo.{cover_ext}", book_data.cover_photo
    #     )

    #     main_ext = get_file_extension(book_data.main_photo.filename)
    #     main_photo_url = upload_to_get_url(
    #         f"{storage_path}/main_photo.{main_ext}", book_data.main_photo
    #     )

    #     # To get the list of other files
    #     for f in extracted_data.other_files:
    #         filename = f["filename"]
    #         bucket.upload(
    #             path=f"{storage_path}/extracted/{filename}",
    #             file=f["data"],
    #             file_options={"content-type": "auto"},
    #         )

    #     # Convert IDs to integers safely
    #     existing_topic_ids = []
    #     for t in book_data.topics:
    #         if isinstance(t.topic_id, (str, int)) and str(t.topic_id).strip() != "":
    #             try:
    #                 existing_topic_ids.append(int(t.topic_id))
    #             except (ValueError, TypeError):
    #                 raise BaseAppException(
    #                     message=f"Invalid topic ID: {t.topic_id}",
    #                     errors=[
    #                         {
    #                             "field": "topics",
    #                             "message": f"Invalid topic ID: {t.topic_id}",
    #                         }
    #                     ],
    #                 )

    #     custom_topics = [t for t in book_data.topics if t.is_custom]

    #     # Query Topics objects by IDs
    #     statement = select(Topic).where(col(Topic.id).in_(existing_topic_ids))
    #     existing_topics: List[Topic] = list(self.session.exec(statement).all())

    #     clean_data: dict = clean_book_json_data(extracted_data.extracted_json)

    #     # Create and save the Book model
    #     book = Book(
    #         slug=book_data.slug,
    #         description=book_data.description,
    #         file_url=file_url,
    #         content=clean_data,
    #         cover_photo_url=cover_photo_url,
    #         main_photo_url=main_photo_url,
    #         name=book_data.book_name,
    #         topics=existing_topics,
    #         author=book_data.author,
    #         user_id=self.current_user.sub,
    #     )
    #     # Add custom topics to the book
    #     for t in custom_topics:
    #         book.custom_topics.append(
    #             {"name": t.name, "category": t.category, "is_custom": True}
    #         )

    #     self.session.add(book)
    #     self.session.commit()
    #     self.session.refresh(book)

    #     book_dict = book.model_dump()
    #     book_dict.pop("id", None)

    #     return book_dict

    async def get_book_by_name_slug(self, bookname: str):
        statement = (
            select(Book).options(selectinload(Book.topics)).where(Book.slug == bookname)
        )

        book = self.session.exec(statement).first()

        if not book:
            raise ValueError("No book found")

        book_dict = book.model_dump()
        book_dict.pop("id", None)

        return book_dict
