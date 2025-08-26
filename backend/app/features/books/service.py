from fastapi import BackgroundTasks, UploadFile
from sqlmodel import Session, select, col
from app.features.auth.schemas import CurrentUser, UserCookies
from .schemas import BookUploadData, UploadedFiles, SelectedTopic
from .models import Book
from app.core.database import supabase
from uuid import uuid4
from app.features.topics.models import Topic
from typing import List
from app.core.exceptions import BaseAppException
from sqlalchemy.orm import selectinload
from .book_to_json import book_to_json
from pathlib import Path
from app.features.notifications.service import NotificationService
from .config import FRONTEND_URL
import tempfile, os, json


class BookService:
    def __init__(
        self,
        db_session: Session,
        current_user: CurrentUser,
        cookies: UserCookies,
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies
        self.notification_service = NotificationService(
            db_session, current_user, cookies
        )

        if not supabase:
            raise ValueError("An internal error occured")

        self.bucket = supabase.storage.from_("books")

    async def upload_file_get_url(
        self,
        path: str,
        file: bytes,
        file_options={"content-type": "auto"},
    ):
        res = self.bucket.upload(
            path=path,
            file=file,
            file_options=file_options,
        )
        if not res:
            raise Exception("Upload failed, please try again")

        public_url = self.bucket.get_public_url(path)
        return public_url

    async def replace_image_src(self, book_json: dict, storage_path: str):
        for chapter in book_json.get("chapters", []):
            for section in chapter.get("sections", []):
                for element in section.get("elements", []):
                    if element.get("type") == "image" and element.get("src"):
                        try:

                            src_path = Path(element["src"])
                            if not src_path.exists():
                                raise ValueError(
                                    f"Image source not found: {src_path.name}"
                                )

                            filename = src_path.name
                            upload_path = f"{storage_path}/extracted/{filename}"

                            with open(src_path, "rb") as f:
                                # Upload and replace src
                                new_src = await self.upload_file_get_url(
                                    upload_path, f.read()
                                )

                            element["src"] = new_src
                        except Exception as e:
                            raise ValueError("Failed to upload image", e)
        return book_json

    async def publish_book(
        self,
        book_data: BookUploadData,
        book_data_files: UploadedFiles,
        existing_topic_ids: list,
    ):
        get_file_extension = lambda filename: (
            filename.split(".")[-1] if "." in filename else ""
        )

        book_extension = book_data.file_name.split(".")[-1]
        user_id = self.current_user.sub
        book_id = f"{uuid4()}.{book_extension}"
        storage_path = f"{user_id}/{book_id}"

        filename = book_data.file_name

        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_file_path = os.path.join(tmp_dir, filename)

            with open(temp_file_path, "wb") as f:
                f.write(book_data_files.pdf_file)

            print("No", "before call")
            book_json = book_to_json(temp_file_path, tmp_dir)
            print("Yes", "After call.")

            if not book_json:
                raise BaseAppException(
                    message="Failed to extract book data",
                    errors=[
                        {
                            "field": "file",
                            "message": "Failed to extract book data",
                        }
                    ],
                )

            book_json = await self.replace_image_src(book_json, storage_path)
            print("Yes", "After call. of replace images")

        file_ext = get_file_extension(book_data.file_name)
        file_url = await self.upload_file_get_url(
            f"{storage_path}/book.{file_ext}", book_data_files.pdf_file
        )

        cover_ext = get_file_extension(book_data.cover_photo_name)
        cover_photo_url = await self.upload_file_get_url(
            f"{storage_path}/cover_photo.{cover_ext}", book_data_files.cover_photo
        )

        main_ext = get_file_extension(book_data.main_photo_name)
        main_photo_url = await self.upload_file_get_url(
            f"{storage_path}/main_photo.{main_ext}", book_data_files.main_photo
        )

        # Convert IDs to integers safely
        custom_topics = [t for t in book_data.topics if t.is_custom]

        # Query Topics objects by IDs
        statement = select(Topic).where(col(Topic.id).in_(existing_topic_ids))
        existing_topics: List[Topic] = list(self.session.exec(statement).all())

        # Create and save the Book model
        book = Book(
            slug=book_data.slug,
            description=book_data.description,
            file_url=file_url,
            content=book_json,
            cover_photo_url=cover_photo_url,
            main_photo_url=main_photo_url,
            name=book_data.book_name,
            topics=existing_topics,
            author=book_data.author,
            user_id=self.current_user.sub,
        )
        # Add custom topics to the book
        for t in custom_topics:
            book.custom_topics.append(
                {"name": t.name, "category": t.category, "is_custom": True}
            )

        self.session.add(book)
        self.session.commit()
        self.session.refresh(book)

        book_dict = book.model_dump()
        book_dict.pop("id", None)

        return json.dumps(book_dict, default=str)

    async def publish_silently(
        self,
        book_data: BookUploadData,
        book_data_files: UploadedFiles,
        existing_topic_ids: list,
    ):
        # try:
        await self.publish_book(book_data, book_data_files, existing_topic_ids)

        # Notify user it done
        base_url = str(FRONTEND_URL)  # e.g., "http://127.0.0.1:8000/"

        # Construct full URL
        book_url = f"{base_url}{book_data.slug}"

        await self.notification_service.create_notification(
            title="Robook",
            message=f"Your intelligence book is now ready, you can access it /{book_data.slug}",
            payload=[
                {
                    "type": "text",
                    "value": "Your intelligence book is now ready, you can access it",
                },
                {
                    "type": "link",
                    "text": book_data.slug,
                    "url": book_url,
                },
            ],
        )
        print("Background task of publishing book done and notifictation")
        

    # except BaseAppException:
    #     pass
    # except ValueError:
    #     pass
    # except Exception:
    #     pass

    async def check_then_publish(
        self,
        background_tasks: BackgroundTasks,
        book_name: str,
        description: str,
        author: str,
        slug: str,
        topics: str,
        file: UploadFile,
        cover_photo: UploadFile,
        main_photo: UploadFile,
    ):
        if not file.filename or not cover_photo.filename or not main_photo.filename:
            raise ValueError("Unnamed files")

        book_data = BookUploadData(
            book_name=book_name,
            slug=slug,
            description=description,
            topics=[SelectedTopic(**t) for t in json.loads(topics)],
            author=author,
            file_name=file.filename,
            cover_photo_name=str(cover_photo.filename),
            main_photo_name=main_photo.filename,
        )

        if not supabase:
            print("Supabase checking", supabase)
            raise ValueError("An internal error occured")

        existed_slug = select(Book).where(Book.slug == book_data.slug)
        existed_slug = self.session.exec(existed_slug).first()
        if existed_slug:
            raise BaseAppException(
                message="Slug already exists, please choose another one.",
                errors=[
                    {
                        "field": "slug",
                        "message": "Slug already exists, please choose another one.",
                    }
                ],
            )

        # Convert IDs to integers safely
        existing_topic_ids = []
        for t in book_data.topics:
            if isinstance(t.topic_id, (str, int)) and str(t.topic_id).strip() != "":
                try:
                    existing_topic_ids.append(int(t.topic_id))
                except (ValueError, TypeError):
                    raise BaseAppException(
                        message=f"Invalid topic ID: {t.topic_id}",
                        errors=[
                            {
                                "field": "topics",
                                "message": f"Invalid topic ID: {t.topic_id}",
                            }
                        ],
                    )

        book_data_files = UploadedFiles(
            pdf_file=await file.read(),
            cover_photo=await cover_photo.read(),
            main_photo=await main_photo.read(),
        )

        if not book_data_files:
            raise ValueError("You must to upload files, Not found uploaded file")

        # Background task to publish
        background_tasks.add_task(
            self.publish_silently,
            book_data,
            book_data_files,
            existing_topic_ids,
        )

        return True

    async def get_book_by_name_slug(self, bookname: str):
        statement = (
            select(Book).options(selectinload(Book.topics)).where(Book.slug == bookname)
        )

        book = self.session.exec(statement).first()

        if not book:
            raise ValueError("No book found")

        book_dict = book.model_dump()
        book_dict.pop("id", None)

        return json.dumps(book_dict, default=str)
