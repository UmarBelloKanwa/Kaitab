from fastapi import BackgroundTasks, UploadFile, HTTPException
from sqlmodel import Session, select, col, func, desc, or_
from app.features.auth.schemas import CurrentUser, UserCookies
from app.core.database import engine
from .schemas import (
    BookUploadData,
    UploadedFiles,
    SelectedTopic,
    BookChapterOut,
    BookCommentCreate,
    BookChapterCommentCreate,
    ReactionCreate,
    BookPostCommentCreate,
)
from .models import (
    Book,
    BookChapter,
    BookComment,
    BookChapterComment,
    BookChapterReaction,
    BookFollower,
    BookPost,
    BookPostLike,
    BookPostComment,
)
from app.core.database import supabase
from pydantic import HttpUrl, TypeAdapter
from uuid import uuid4, UUID
from app.features.topics.models import Topic
from typing import List
from app.core.exceptions import BaseAppException
from sqlalchemy.orm import selectinload
from .robook_ai import book_to_json, generate_social_post
from pathlib import Path
from app.features.notifications.service import NotificationService
from .config import FRONTEND_URL
from random import sample, shuffle
import tempfile, os, json, asyncio


class BookService:
    def __init__(
        self,
        db_session: Session,
        current_user: CurrentUser,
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

        self.bucket = supabase.storage.from_("books")

    async def upload_file_get_url(
        self,
        path: str,
        file: bytes,
        file_options={"content-type": "auto"},
    ) -> HttpUrl:
        res = self.bucket.upload(
            path=path,
            file=file,
            file_options=file_options,
        )
        if not res:
            raise Exception("Upload failed, please try again")

        url_str = self.bucket.get_public_url(path)
        public_url: HttpUrl = TypeAdapter(HttpUrl).validate_python(url_str)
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
        user_public_id = self.current_user.sub
        book_public_id = f"{uuid4()}.{book_extension}"
        storage_path = f"{user_public_id}/{book_public_id}"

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
        file_url: HttpUrl = await self.upload_file_get_url(
            f"{storage_path}/book.{file_ext}", book_data_files.pdf_file
        )

        cover_ext = get_file_extension(book_data.cover_photo_name)
        cover_photo_url: HttpUrl = await self.upload_file_get_url(
            f"{storage_path}/cover_photo.{cover_ext}", book_data_files.cover_photo
        )

        main_ext = get_file_extension(book_data.main_photo_name)
        main_photo_url: HttpUrl = await self.upload_file_get_url(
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
            chapters=[],  # Will add chapters later
            cover_photo_url=cover_photo_url,
            main_photo_url=main_photo_url,
            name=book_data.book_name,
            topics=existing_topics,
            author=book_data.author,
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
        # try:
        asyncio.run(self.publish_book(book_data, book_data_files, existing_topic_ids))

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

    async def get_book_by_name_slug(self, bookname: str):
        statement = select(Book).where(Book.slug == bookname)

        book = self.session.exec(statement).first()

        if not book:
            raise ValueError("No book found")

        book_dict = book.model_dump()

        book_dict.pop("id", None)
        return book_dict

    async def get_book_chapters(self, slug: str, limit: int = 10, offset: int = 0):
        # Fetch book with chapters preloaded
        statement = (
            select(Book)
            .where(Book.slug == slug)
            .options(
                selectinload(Book.chapters).selectinload(BookChapter.comments),
                selectinload(Book.chapters).selectinload(BookChapter.reactions),
            )
        )
        book = self.session.exec(statement).first()
        if not book:
            raise HTTPException(404, detail="Book not found")

        # Paginate chapters
        chapters = book.chapters[offset : offset + limit]

        # Convert to schema
        return [BookChapterOut.model_validate(ch) for ch in chapters]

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

    async def post_book_comment(self, comment: BookCommentCreate):
        # Use public id for incoming req
        statement = select(Book).where(Book.public_id == comment.book_public_id)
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

        if book.user_public_id == self.current_user.sub:
            print("The author of the book is commented")
            return new_comment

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

        return new_comment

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

    async def list_book_comments(self, book_public_id: UUID):
        statement = select(BookComment).where(
            BookComment.book_public_id == book_public_id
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

    async def post_chapter_comment(self, comment: BookChapterCommentCreate):
        statement = select(BookChapter).where(
            BookChapter.public_id == comment.chapter_public_id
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

        if chapter.book.user_public_id == self.current_user.sub:
            return new_comment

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

        return new_comment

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

    async def add_or_update_reaction(self, reaction: ReactionCreate):
        user_public_id = self.current_user.sub
        # 1. Check if chapter exists
        chapter = self.session.exec(
            select(BookChapter).where(
                BookChapter.public_id == reaction.chapter_public_id
            )
        ).first()
        if not chapter:
            raise ValueError("Chapter not found")

        # 2. Check if user already reacted
        existing_reaction = self.session.exec(
            select(BookChapterReaction).where(
                BookChapterReaction.chapter_public_id == reaction.chapter_public_id,
                BookChapterReaction.user_public_id == user_public_id,
            )
        ).first()

        if existing_reaction:
            # update reaction type if different
            if existing_reaction.reaction_type != reaction.type:
                existing_reaction.reaction_type = reaction.type
                self.session.add(existing_reaction)
        else:
            # create new reaction
            new_reaction = BookChapterReaction(
                chapter_public_id=reaction.chapter_public_id,
                user_public_id=user_public_id,
                reaction_type=reaction.type,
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

    @staticmethod
    def create_daily_book_posts():
        print("Call to create post")
        with Session(engine) as session:
            books = session.exec(select(Book)).all()

            for book in books:
                chapters = list(book.chapters)
                print(f"Book: {book.name}, Chapters found: {len(chapters)}")
                if not chapters:
                    print("No chapters found, skipping...", chapters)
                    continue  # skip books with no chapters

                if len(chapters) > 3:
                    chapters_to_use = sample(chapters, 3)
                else:
                    chapters_to_use = chapters

                # Shuffle chapters to create a varied combination
                shuffle(chapters_to_use)

                # Combine content from all selected chapters
                combined_content = ""
                combined_title = ""
                for chapter in chapters_to_use:
                    combined_content += f"{chapter.title}:\n{chapter.content}\n\n"
                    combined_title += f"{chapter.title} "

                content = generate_social_post(
                    chapter_content={"book_content": combined_content},
                    book_name=book.name,
                    chapter_title=combined_title.strip(),
                )

                if content:
                    post = BookPost(
                        book_public_id=book.public_id,
                        content=content,
                    )
                    session.add(post)

            session.commit()

    async def add_book_post_comment(self, post_comment: BookPostCommentCreate):
        statement = select(BookPost).where(
            BookPost.public_id == post_comment.post_public_id
        )
        post = self.session.exec(statement).first()

        if not post:
            raise ValueError("Post not found")

        new_comment = BookPostComment(
            user_public_id=self.current_user.sub,
            comment_text=post_comment.comment_text,
            post_public_id=post.public_id,
        )

        self.session.add(new_comment)
        self.session.commit()
        self.session.refresh(new_comment)

        if (
            post.book_public_id == self.current_user.sub
            or post.book.user_public_id == self.current_user.sub
        ):
            print("The author of the post is commented")
            return new_comment

        await self.notification_service.create_notification(
            user_public_id=post.book.user_public_id,
            title="New comment on your Robook post",
            message=f"You have a new comment on your book post",
            payload=[
                {
                    "type": "text",
                    "value": "You have a new comment on your Robook post",
                },
                {
                    "type": "link",
                    "text": "View Post",
                    "url": f"{FRONTEND_URL}posts/{post.public_id}",
                },
            ],
        )

        return new_comment

    async def remove_book_post_comment(self, comment_public_id: UUID):
        # Find the comment
        statement = select(BookPostComment).where(
            BookPostComment.public_id == comment_public_id
        )
        comment = self.session.exec(statement).first()

        if not comment:
            raise ValueError("Comment not found")

        # Check permissions: only comment owner or post author can delete
        post = self.session.exec(
            select(BookPost).where(BookPost.public_id == comment.post_public_id)
        ).first()
        if not post:
            raise ValueError("Post not found")

        if (
            comment.user_public_id != self.current_user.sub
            and post.book.user_public_id != self.current_user.sub
        ):
            raise PermissionError("You are not allowed to delete this comment")

        # Remove it
        self.session.delete(comment)
        self.session.commit()

        return {"message": "Comment deleted successfully"}

    async def list_book_post_comments(self, post_public_id: UUID):
        statement = select(BookPostComment).where(
            BookPostComment.post_public_id == post_public_id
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

    async def add_like_on_book_post(self, post_public_id: UUID):
        # 1. Ensure the post exists
        post = self.session.exec(
            select(BookPost).where(BookPost.public_id == post_public_id)
        ).first()

        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        # 2. Check if already liked
        existing = self.session.exec(
            select(BookPostLike).where(
                BookPostLike.post_public_id == post_public_id,
                BookPostLike.user_public_id == self.current_user.sub,
            )
        ).first()

        if existing:
            return existing  # already liked

        # 3. Create new like
        like = BookPostLike(
            post_public_id=post_public_id,
            user_public_id=self.current_user.sub,
        )
        self.session.add(like)
        self.session.commit()
        self.session.refresh(like)
        return like

    async def remove_like_on_book_post(self, post_public_id: UUID):
        statement = select(BookPostLike).where(
            BookPostLike.post_public_id == post_public_id,
            BookPostLike.user_public_id == self.current_user.sub,
        )
        like = self.session.exec(statement).first()

        if not like:
            raise ValueError("Not liked this post")

        self.session.delete(like)
        self.session.commit()
        return {"status": "unliked"}

    async def amounts_of_likes_on_book_post(self, post_public_id: UUID):
        statement = select(func.count()).where(
            BookPostLike.post_public_id == post_public_id
        )
        count = self.session.exec(statement).one()
        return {"post_public_id": str(post_public_id), "like_count": count}

    async def get_book_posts(
        self, book_public_id: UUID, limit: int = 10, offset: int = 0
    ) -> List[BookPost]:
        # First check if the book exists
        book = self.session.scalar(select(Book).where(Book.public_id == book_public_id))
        if not book:
            raise ValueError("Book not found")

        # Get posts for that book
        statement = (
            select(BookPost)
            .where(BookPost.book_public_id == book.public_id)
            .order_by(desc(BookPost.created_at))
            .offset(offset)
            .limit(limit)
        )

        result = self.session.exec(statement)
        posts = list(result.all())

        return posts

    async def get_all_books_posts(self, limit: int = 10, offset: int = 0):
        statement = (
            select(BookPost)
            .order_by(desc(BookPost.created_at))
            .offset(offset)
            .limit(limit)
        )

        result = self.session.exec(statement)
        print("results", result)
        posts = list(result.all())
        print("posts", posts)

        return posts

    async def search_books(
        self, query: str, limit: int = 10, offset: int = 0
    ):
        # Books
        book_statement = (
            select(Book)
            .where(
                or_(
                    col(Book.name).ilike(f"%{query}%"),
                    col(Book.description).ilike(f"%{query}%"),
                    col(Book.author).ilike(f"%{query}%"),
                )
            )
            .offset(offset)
            .limit(limit)
        )
        books = self.session.exec(book_statement).all()

        # Posts
        post_statement = (
            select(BookPost)
            .where(col(BookPost.content).ilike(f"%{query}%"))
            .offset(offset)
            .limit(limit)
        )
        posts = self.session.exec(post_statement).all()

        # Chapters
        chapter_statement = (
            select(BookChapter)
            .where(col(BookChapter.title).ilike(f"%{query}%"))
            .offset(offset)
            .limit(limit)
        )
        chapters = self.session.exec(chapter_statement).all()

        return {
            "books": books,
            "posts": posts,
            "chapters": chapters,
            "total_count": len(books) + len(posts) + len(chapters)
        }
