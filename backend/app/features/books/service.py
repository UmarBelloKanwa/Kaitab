from fastapi import BackgroundTasks, UploadFile, HTTPException
from sqlmodel import Session, select, col, func
from sqlalchemy.orm import selectinload
from app.features.auth.schemas import CurrentUser, UserCookies
from .schemas import (
    BookUploadData,
    UploadedFiles,
    SelectedTopic,
    BookChapterOut,
    BookCommentCreate,
    BookChapterCommentCreate,
    CommentCreate
)
from .models import (
    Book,
    BookChapter,
    BookComment,
    BookChapterComment,
    BookChapterReaction,
    BookFollower,
)
from app.core.database import supabase
from uuid import uuid4, UUID
from app.features.topics.models import Topic
from typing import List
from app.core.exceptions import BaseAppException
from .robook_ai import book_to_json
from pathlib import Path
from app.features.notifications.service import NotificationService
from app.core.config import FRONTEND_URL
from ..authors.service import AuthorService
import tempfile, os, json, asyncio
from ..users.constants import UserBuckets
from ..users.models import UserFile
from .constants import ReactionType
import json


class BookService:
    def __init__(
        self,
        db_session: Session,
        current_user: CurrentUser | None,
        cookies: UserCookies,
    ):
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies
        self.notification_service = NotificationService(
            db_session, current_user, cookies
        )

        if not supabase:
            raise ValueError("An internal error occured")

        self.public_bucket = supabase.storage.from_(UserBuckets.PUBLIC_ASSETS.value)
        self.private_bucket = supabase.storage.from_(UserBuckets.PRIVATE_ASSETS.value)

        self.author_service = AuthorService(
            db_session=self.session,
            current_user=self.current_user,
            cookies=self.cookies,
        )


    async def upload_file_get_url(
        self,
        bucket_name: UserBuckets,
        path: str,
        file: bytes,
        file_options={"content-type": "auto"},
    ) -> str:
        # choose correct bucket
        bucket = (
            self.public_bucket
            if bucket_name == UserBuckets.PUBLIC_ASSETS
            else self.private_bucket
        )

        # upload the file
        res = bucket.upload(path=path, file=file, file_options=file_options)
        if not res:
            raise Exception("Upload failed, please try again")

        url = None
        
        # For public bucket → return permanent public URL
        if bucket_name == UserBuckets.PUBLIC_ASSETS:
            url = bucket.get_public_url(path)
        
        user_file = UserFile(
            bucket=bucket_name,
            user_public_id=self.current_user.sub,
            path=path,
        )
        
        self.session.add(user_file)
        self.session.flush()

        return url if url else path

    def get_file_url(self, bucket_name: UserBuckets, path: str, expires_in=3600) -> str: # Expires in 1 hour
        if bucket_name == UserBuckets.PUBLIC_ASSETS:
            return self.public_bucket.get_public_url(path)
        if bucket_name == UserBuckets.PRIVATE_ASSETS:
            return self.private_bucket.create_signed_url(path, expires_in).get("signedURL")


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
        user_public_id = self.current_user.sub

        book_public_id = f"{uuid4()}" # I want book public id to be same with db book public id
        storage_path = f"users/{user_public_id}/books/{book_public_id}.{book_extension}"

        filename = book_data.file_name

        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_file_path = os.path.join(tmp_dir, filename)

            with open(temp_file_path, "wb") as f:
                f.write(book_data_files.pdf_file)

            book_json = book_to_json(temp_file_path, tmp_dir)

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

        # Store the book json, pdf
        # Convert dict to JSON bytes
        book_json_bytes = json.dumps(book_json, ensure_ascii=False, indent=2).encode("utf-8")

        # Define the JSON file path
        book_json_file_path = f"{storage_path}/book.json"

        # Upload to Supabase (private)
        await self.upload_file_get_url(
            path=book_json_file_path,
            file=book_json_bytes,
            bucket_name=UserBuckets.PRIVATE_ASSETS,  
            file_options={"content-type": "application/json"}
        )

        file_ext = get_file_extension(book_data.file_name)
        book_pdf_file_path = f"{storage_path}/book.{file_ext}"
        
        await self.upload_file_get_url(
            path=book_pdf_file_path,
            file=book_data_files.pdf_file, 
            bucket_name= UserBuckets.PRIVATE_ASSETS
        )

        cover_ext = get_file_extension(book_data.cover_photo_name)
        cover_photo_url: str = await self.upload_file_get_url(
            path=f"{storage_path}/cover_photo.{cover_ext}", 
            file=book_data_files.cover_photo,
            bucket_name= UserBuckets.PUBLIC_ASSETS
        )

        main_ext = get_file_extension(book_data.main_photo_name)
        main_photo_url: str = await self.upload_file_get_url(
            path=f"{storage_path}/main_photo.{main_ext}", 
            file=book_data_files.main_photo,
            bucket_name=UserBuckets.PUBLIC_ASSETS
        )

        # Convert IDs to integers safely
        custom_topics = [t for t in book_data.topics if t.is_custom]

        # Query Topics objects by IDs
        statement = select(Topic).where(col(Topic.id).in_(existing_topic_ids))
        existing_topics: List[Topic] = list(self.session.exec(statement).all())

        # Ensure author profile exists
        author = self.author_service.get_author()

        if not author:
            # Create a basic author profile if not exists
            author = self.author_service.create_author_profile()

        # Create and save the Book model
        book = Book(
            public_id=book_public_id,
            slug=book_data.slug,
            extra_metadata=book_json.get("metadata", {}),
            description=book_data.description,
            chapters=[],  # Will add chapters later
            cover_photo_url=str(cover_photo_url),
            main_photo_url=str(main_photo_url),
            name=book_data.book_name,
            topics=existing_topics,
            # author_name=book_data.author,
            author_public_id=author.public_id,
            user_public_id=self.current_user.sub,
        )

        # Add custom topics to the book
        for t in custom_topics:
            book.custom_topics.append(
                {"name": t.name, "category": t.category, "is_custom": True}
            )
        
       
        # 🔑 Flush so book.id is available
        self.session.add(book)
        self.session.flush()

        for chapter in book_json.get("chapters", []):
            if book and book.id:
                new_chapter = BookChapter(
                    title=chapter.get("title", "Untitled Chapter"),
                    content=chapter,
                    book_public_id=book.public_id,
                )
                self.session.add(new_chapter)

        self.session.commit()
        self.session.refresh(book)

        book_dict = book.model_dump()
        book_dict.pop("id", None)

        return json.dumps(book_dict, default=str)

    def publish_silently(
        self,
        book_data: BookUploadData,
        book_data_files: UploadedFiles,
        existing_topic_ids: list,
    ):
        try:
            asyncio.run(self.publish_book(book_data, book_data_files, existing_topic_ids))
        except Exception as e:

            import traceback
            print(f"❌ Error while publishing book {book_data.book_name}: {e}")
            traceback.print_exc()  # This prints the full stack trace

            asyncio.run(
                self.notification_service.create_notification(
                    title=book_data.book_name,
                    message=f"An unexpected error occured while publishing {book_data.book_name}, please try again letter",
                )
            )
            return

        # Notify user it done
        base_url = str(FRONTEND_URL)  # e.g., "http://127.0.0.1:8000/"

        # Construct full URL
        book_url = f"{base_url}{book_data.slug}"

        asyncio.run(
            self.notification_service.create_notification(
                title=book_data.book_name,
                message=f"Your intelligence Robook is now ready, you can access it /{book_data.slug}",
                payload=[
                    {
                        "type": "text",
                        "value": "Your intelligence Robook is now ready, you can access it",
                    },
                    {
                        "type": "link",
                        "text": book_data.slug,
                        "url": book_url,
                    },
                ],
            )
        )
        print("Background task of publishing book done and notifictation")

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
        asyncio.create_task(
            asyncio.to_thread(
                self.publish_silently,
                book_data,
                book_data_files,
                existing_topic_ids,
            )
        )

        return True

    async def get_book_by_name_slug(self, slug: str):
        statement = (
            select(Book)
            .where(Book.slug == slug)
            .options(selectinload(Book.author))
            .options(selectinload(Book.topics))
            .options(selectinload(Book.followers))
        )
        book = self.session.exec(statement).first()

        if not book:
            raise ValueError("No book found")

        # Convert to dict manually to include topics
        book_dict = book.model_dump()
        book_dict["topics"] = [topic.name for topic in book.topics]
        book_dict["custom_topics"] = [topic["name"] for topic in book.custom_topics]
        book_dict["followers_count"] = len(book.followers)
        
        book_dict["can_follow"] = True
        book_dict["is_following"] = False

        if self.current_user:
            book_dict["can_follow"] = self.current_user.sub != book.user_public_id
            book_dict["is_following"] = self.is_following(book.public_id)
        
         # Author
        if book.author:
            book_dict["author"] = {
                "public_id": book.author.public_id,
                "name": book.author.name,
                # "bio": book.author.about_self,
                "profile_photo_url": book.author.profile_picture,
                # "username": book.author.username,
            }

        book_dict.pop("id", None)
        
        return book_dict
    
    def is_following(self, book_public_id: UUID) -> bool:
        if not self.current_user:
            return False
        
        statement = (
            select(BookFollower)
            .where(
                BookFollower.book_public_id == book_public_id,
                BookFollower.user_public_id == self.current_user.sub,
            )
        )
        result = self.session.exec(statement).first()
        return result is not None
    
    async def get_chapter(self, chapter_public_id: UUID):
        user_public_id = self.current_user.sub if self.current_user else None

        # --- Subquery for reaction count ---
        reaction_counts_subq = (
            select(
                BookChapterReaction.chapter_public_id,
                func.count(BookChapterReaction.id).label("reaction_count"),
            )
            .group_by(BookChapterReaction.chapter_public_id)
            .subquery()
        )

        # --- Subquery for comment count ---
        comment_counts_subq = (
            select(
                BookChapterComment.chapter_public_id,
                func.count(BookChapterComment.id).label("comment_count"),
            )
            .group_by(BookChapterComment.chapter_public_id)
            .subquery()
        )

        # --- Subquery for user's reaction ---
        user_likes_subq = None
        if user_public_id:
            user_likes_subq = (
                select(BookChapterReaction.chapter_public_id)
                .where(BookChapterReaction.user_public_id == user_public_id)
                .subquery()
            )

        # --- Main chapter query ---
        statement = (
            select(
                BookChapter,
                reaction_counts_subq.c.reaction_count,
                comment_counts_subq.c.comment_count,
                (
                    BookChapter.public_id.in_(
                        select(user_likes_subq.c.chapter_public_id)
                    )
                    if user_likes_subq is not None
                    else False
                ).label("liked_by_user"),
            )
            .where(BookChapter.public_id == chapter_public_id)
            .outerjoin(
                reaction_counts_subq,
                BookChapter.public_id == reaction_counts_subq.c.chapter_public_id,
            )
            .outerjoin(
                comment_counts_subq,
                BookChapter.public_id == comment_counts_subq.c.chapter_public_id,
            )
            .options(selectinload(BookChapter.book).selectinload(Book.author))
        )

        row = self.session.exec(statement).first()
        if not row:
            raise HTTPException(status_code=404, detail="Chapter not found")

        chapter, reaction_count, comment_count, liked_by_user = row
        
        # --- Serialize chapter ---
        data = chapter.model_dump(exclude=["id", "reactions", "comments"])

          # --- Serialize book and author ---
        if chapter.book:
            book_data = chapter.book.model_dump(exclude=["id", "chapters"])
            if chapter.book.author:
                book_data["author"] = chapter.book.author.model_dump(exclude=["id", "books"])
            data["book"] = book_data
        else:
            data["book"] = None

        # --- Serialize data ---
        data["reaction_count"] = reaction_count or 0
        data["comment_count"] = comment_count or 0
        data["liked_by_user"] = bool(liked_by_user)

        return data

    async def get_book_chapters(
        self,
        slug: str,
        limit: int = 10,
        offset: int = 0,
    ):
        user_public_id = self.current_user.sub

        # Fetch the book
        book_stmt = select(Book).where(Book.slug == slug)
        book = self.session.exec(book_stmt).first()
        if not book:
            raise HTTPException(404, detail="Book not found")

        # Subquery to count reactions per chapter
        reaction_counts_subq = (
            select(
                BookChapterReaction.chapter_public_id,
                func.count(BookChapterReaction.id).label("reaction_count"),
            )
            .group_by(BookChapterReaction.chapter_public_id)
            .subquery()
        )

        # Subquery to count comments per chapter
        comment_counts_subq = (
            select(
                BookChapterComment.chapter_public_id,
                func.count(BookChapterComment.id).label("comment_count"),
            )
            .group_by(BookChapterComment.chapter_public_id)
            .subquery()
        )

        # Subquery to check if the current user reacted
        user_likes_subq = (
            select(BookChapterReaction.chapter_public_id)
            .where(BookChapterReaction.user_public_id == user_public_id)
            .subquery()
        )

        # Fetch chapters with counts and liked status
        statement = (
            select(
                BookChapter,
                reaction_counts_subq.c.reaction_count,
                comment_counts_subq.c.comment_count,
                (BookChapter.public_id.in_(select(user_likes_subq.c.chapter_public_id))).label("liked_by_user"),
            )
            .where(BookChapter.book_public_id == book.public_id)
            .outerjoin(
                reaction_counts_subq,
                BookChapter.public_id == reaction_counts_subq.c.chapter_public_id,
            )
            .outerjoin(
                comment_counts_subq,
                BookChapter.public_id == comment_counts_subq.c.chapter_public_id,
            )
            .offset(offset)
            .limit(limit)
        )

        results = []
        for row in self.session.exec(statement):
            chapter, reaction_count, comment_count, liked_by_user = row
            ch_data = chapter.model_dump(exclude=["id", "reactions", "comments"])
            ch_data["reaction_count"] = reaction_count or 0
            ch_data["comment_count"] = comment_count or 0
            ch_data["liked_by_user"] = bool(liked_by_user)
            results.append(ch_data)
        
        # import json

        # print(json.dumps(results, indent=2, default=str))
        
        return results
    
    async def follow_book(self, book_public_id: UUID):
        # 1. Ensure the book exists
        book = self.session.exec(
            select(Book).where(Book.public_id == book_public_id)
        ).first()

        if not book:
            raise HTTPException(status_code=404, detail="Book not found")

        # 2. Check if already following
        existing = self.session.exec(
            select(BookFollower).where(
                BookFollower.book_public_id == book_public_id,
                BookFollower.user_public_id == self.current_user.sub,
            )
        ).first()

        if existing:
            return existing  # already following

        # 3. Create new follow
        follow = BookFollower(
            book_public_id=book_public_id,
            user_public_id=self.current_user.sub,
        )
        self.session.add(follow)
        self.session.commit()
        self.session.refresh(follow)
        return follow

    async def unfollow_book(self, book_public_id: UUID):
        statement = select(BookFollower).where(
            BookFollower.book_public_id == book_public_id,
            BookFollower.user_public_id == self.current_user.sub,
        )
        follow = self.session.exec(statement).first()

        if not follow:
            raise ValueError("Not following this book")

        self.session.delete(follow)
        self.session.commit()
        return {"status": "unfollowed"}

    async def get_followers(self, book_public_id: UUID):
        statement = select(BookFollower).where(
            BookFollower.book_public_id == book_public_id
        )
        followers = self.session.exec(statement).all()
        return [
            {"user_public_id": f.user_public_id, "created_at": f.created_at}
            for f in followers
        ]

    async def post_book_comment(self, book_slug: str, comment: CommentCreate):
        if not self.current_user:
            raise HTTPException(status_code=401, detail="Authentication required")
        # Use public id for incoming req
        statement = select(Book).where(Book.slug == book_slug)
        book = self.session.exec(statement).first()

        if not book:
            raise ValueError("Book not found")

        # Use book id for relationship
        new_comment = BookComment(
            user_public_id=self.current_user.sub,
            comment_text=comment.comment_text,
            book_public_id=book.public_id,
        )

        self.session.add(new_comment)
        self.session.commit()
        self.session.refresh(new_comment)

        comment =  {
            "public_id": str(new_comment.public_id),
            "user": {
                "public_id": new_comment.user.public_id,
                "name": new_comment.user.full_name,
            },
            "comment_text": new_comment.comment_text,
            "created_at": new_comment.created_at.isoformat(),
        }

        if book.user_public_id == self.current_user.sub:
            print("The author of the book is commented")
            return comment

        await self.notification_service.create_notification(
            user_public_id=book.user_public_id,
            title=book.name,
            message=f"You have a new comment on your Robook /{book.slug}",
            payload=[
                {
                    "type": "text",
                    "value": "You have a new comment on your Robook",
                },
                {
                    "type": "link",
                    "text": book.slug,
                    "url": f"{FRONTEND_URL}{book.slug}",
                },
            ],
        )

        return comment

    async def remove_book_comment(self, comment_public_id: UUID):
        # Find the comment
        statement = select(BookComment).where(
            BookComment.public_id == comment_public_id
        )
        comment = self.session.exec(statement).first()

        if not comment:
            raise ValueError("Comment not found")

        # Check permissions: only comment owner or book author can delete
        book = self.session.exec(
            select(Book).where(Book.public_id == comment.book_public_id)
        ).first()
        if not book:
            raise ValueError("Book not found")

        if (
            comment.user_public_id != self.current_user.sub
            and book.user_public_id != self.current_user.sub
        ):
            raise PermissionError("You are not allowed to delete this comment")

        # Remove it
        self.session.delete(comment)
        self.session.commit()

        return {"message": "Comment deleted successfully"}

    async def list_book_comments(self, book_slug: str):
        book = self.session.exec(select(Book).where(Book.slug == book_slug)).first()
        if not book:
            raise ValueError("Book not found")
        statement = select(BookComment).where(
            BookComment.book_public_id == book.public_id
        )
        results = self.session.exec(statement).all()

        comments = []
        for comment in results:
            comments.append(
                {
                    "public_id": str(comment.public_id),
                    "user": {
                        "public_id": comment.user.public_id if comment.user else None,
                        "name": comment.user.full_name if comment.user else "Unknown",
                    },
                    "comment_text": comment.comment_text,
                    "created_at": comment.created_at.isoformat(),
                }
            )
        return comments

    async def post_chapter_comment(self, comment: CommentCreate, chapter_public_id: UUID):
        statement = select(BookChapter).where(
            BookChapter.public_id == chapter_public_id
        )
        chapter = self.session.exec(statement).first()

        if not chapter:
            raise ValueError("Chapter not found")

        new_comment = BookChapterComment(
            user_public_id=self.current_user.sub,
            comment_text=comment.comment_text,
            chapter_public_id=chapter.public_id,
        )

        self.session.add(new_comment)
        self.session.commit()
        self.session.refresh(new_comment)

        comment =  {
            "public_id": str(new_comment.public_id),
            "user": {
                "public_id": new_comment.user.public_id,
                "name": new_comment.user.full_name,
            },
            "comment_text": new_comment.comment_text,
            "created_at": new_comment.created_at.isoformat(),
        }

        if chapter.book.user_public_id == self.current_user.sub:
            return comment

        chapter_url = f"{chapter.book.slug}/{chapter.public_id}"

        await self.notification_service.create_notification(
            user_public_id=chapter.book.user_public_id,
            title=chapter.book.name,
            message=f"You have a new comment on your Robook Chapter /{chapter_url}",
            payload=[
                {
                    "type": "text",
                    "value": "You have a new comment on your Robook",
                },
                {
                    "type": "link",
                    "text": chapter.title,
                    "url": f"{FRONTEND_URL}{chapter_url}",
                },
            ],
        )

        return comment

    async def remove_chapter_comment(self, comment_public_id: UUID):
        # 1. Fetch the comment
        statement = select(BookChapterComment).where(
            BookChapterComment.public_id == comment_public_id
        )
        comment = self.session.exec(statement).first()

        if not comment:
            raise HTTPException(status_code=404, detail="Comment not found")

        # 2. Ensure only author of the comment OR the book owner can delete
        chapter = self.session.exec(
            select(BookChapter).where(
                BookChapter.public_id == comment.chapter_public_id
            )
        ).first()

        if not chapter:
            raise HTTPException(status_code=404, detail="Chapter not found")

        if (
            comment.user_public_id != self.current_user.sub
            and chapter.book.user_public_id != self.current_user.sub
        ):
            raise HTTPException(
                status_code=403, detail="Not allowed to delete this comment"
            )

        # 3. Delete and commit
        self.session.delete(comment)
        self.session.commit()
        return {"message": "Comment removed successfully"}

    async def list_chapter_comments(self, chapter_public_id: UUID):
        statement = select(BookChapterComment).where(
            BookChapterComment.chapter_public_id == chapter_public_id
        )
        results = self.session.exec(statement).all()

        comments = [
            {
                "public_id": str(c.public_id),
                "user": {
                    "public_id": c.user.public_id,
                    "name": c.user.full_name,
                },
                "comment_text": c.comment_text,
                "created_at": c.created_at.isoformat(),
            }
            for c in results
        ]

        return comments

    async def add_like_reaction(self, chapter_public_id: UUID):
        user_public_id = self.current_user.sub
        # 1. Check if chapter exists
        chapter = self.session.exec(
            select(BookChapter).where(
                BookChapter.public_id == chapter_public_id
            )
        ).first()
        if not chapter:
            raise ValueError("Chapter not found")

        # 2. Check if user already reacted
        existing_reaction = self.session.exec(
            select(BookChapterReaction).where(
                BookChapterReaction.chapter_public_id == chapter_public_id,
                BookChapterReaction.user_public_id == user_public_id,
            )
        ).first()

        if existing_reaction: return
        
        else:
            # create new reaction
            new_reaction = BookChapterReaction(
                chapter_public_id=chapter_public_id,
                user_public_id=user_public_id,
                reaction_type=ReactionType.LIKE,
            )
            self.session.add(new_reaction)

        # 3. Commit and refresh
        self.session.commit()
        self.session.refresh(chapter)

        return {"message": "Reaction recorded"}

    async def remove_reaction(self, chapter_public_id: UUID):
        reaction = self.session.exec(
            select(BookChapterReaction).where(
                BookChapterReaction.chapter_public_id == chapter_public_id,
                BookChapterReaction.user_public_id == self.current_user.sub,
            )
        ).first()

        if not reaction:
            raise ValueError("No reaction found to remove")

        self.session.delete(reaction)
        self.session.commit()
        return {"message": "Reaction removed"}

    async def list_reactions(self, chapter_public_id: UUID):
        # aggregate counts
        results = self.session.exec(
            select(BookChapterReaction.reaction_type, func.count())
            .where(BookChapterReaction.chapter_public_id == chapter_public_id)
            .group_by(BookChapterReaction.reaction_type)
        ).all()

        # convert to dict
        counts = {rtype: count for rtype, count in results}
        return counts
    
    async def get_followed_robooks(self, limit: int = 10, offset: int = 0):
        statement = select(BookFollower).where(
            BookFollower.user_public_id == self.current_user.sub
        ).limit(limit).offset(offset)
        follows = self.session.exec(statement).all()
        book_ids = [follow.book_public_id for follow in follows]

        if not book_ids:
            return []

        books_statement = select(Book).where(
            col(Book.public_id).in_(book_ids)
        )
        books = self.session.exec(books_statement).all()
        return books
    
    def _serialize_book(self, book: Book):
        book_dict = book.model_dump()

        # Defaults
        book_dict["can_follow"] = True
        book_dict["is_following"] = False

        if self.current_user:
            book_dict["can_follow"] = self.current_user.sub != book.user_public_id
            book_dict["is_following"] = self.is_following(book.public_id)

        # Relationship data
        book_dict["topics"] = [topic.name for topic in book.topics]

        book_dict["custom_topics"] = [
            topic.get("name") for topic in book.custom_topics
        ] if book.custom_topics else []

        book_dict["followers_count"] = len(book.followers)
        book_dict["comments_count"] = len(book.comments)

        return book_dict

    
    async def get_robooks_to_follow(self, limit: int = 10, offset: int = 0):
        user_id = self.current_user.sub if self.current_user else uuid4()

        statement = (
            select(Book)
        #  .where(Book.user_public_id != user_id)
            .options(
                selectinload(Book.comments),
                selectinload(Book.topics),
                selectinload(Book.followers)
            )
            .limit(limit)
            .offset(offset)
        )

        books = self.session.exec(statement).all()

        if not books:
            return []  # return empty list, not an exception (same behavior as normal endpoints)

        # Reuse our beautiful transformation.
        return [self._serialize_book(book) for book in books]

        