from fastapi import HTTPException, UploadFile, File
from sqlmodel import Session, select, col, func
from sqlalchemy.orm import selectinload
from ..auth.schemas import CurrentUser, UserCookies
from .schemas import UpdateAuthorProfile
from ..users.models import (
    User,
)
from ..books.models import Book, BookFollower
from .models import AuthorProfile, AuthorFollower
from app.core.database import supabase
from pydantic import HttpUrl, TypeAdapter
from typing import Literal
from ..users.constants import UserBuckets
from ..users.models import UserFile
import uuid
from uuid import UUID
import re


class AuthorService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser | None, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

        if not supabase:
            raise ValueError("An internal error occured")

        self.public_bucket = supabase.storage.from_(UserBuckets.PUBLIC_ASSETS.value)
        self.private_bucket = supabase.storage.from_(UserBuckets.PRIVATE_ASSETS.value)

    def slugify_name(name: str) -> str:
        """Turn any name into a URL-safe base handle."""
        s = name.lower().strip()
        s = re.sub(r'[^a-z0-9]+', '', s)  # remove spaces, symbols
        return s or "user"  # fallback if name was empty or all symbols

    def generate_unique_handle(self, base_name: str) -> str:
        base = self.slugify_name(base_name)
        candidate = base
        counter = 1

        # keep looping until we find a handle that isn't taken
        while self.session.exec(
            select(User).where(User.handle_normalized == candidate)
        ).first():
            candidate = f"{base}{counter}"
            counter += 1

        return candidate

    def get_author(self, author_handle: str):
        statement = select(AuthorProfile).where(
            AuthorProfile.handle == author_handle
        )
        author = self.session.exec(statement).first()
        if not author:
            return None

        # count followers efficiently
        followers_count_stmt = (
            select(func.count())
            .select_from(AuthorFollower)
            .where(AuthorFollower.author_public_id == author.public_id)
        )
        followers_result = self.session.exec(followers_count_stmt)
        followers_count = followers_result.first()[0] if followers_result.first() else 0

        author_dict = author.model_dump(exclude=["id", "followers"])
        author_dict["followers_count"] = followers_count
        author_dict["can_follow"] = True
        author_dict["is_following"] = False

        if self.current_user:
            author_dict["can_follow"] = author.user_public_id != self.current_user.sub
            author_dict["is_following"] = self.is_following(author.public_id)
        
        return author_dict
    
    def is_following(self, author_public_id: UUID) -> bool:
        statement = (
            select(AuthorFollower)
            .where(
                AuthorFollower.author_public_id == author_public_id,
                AuthorFollower.user_public_id == self.current_user.sub,
            )
        )
        result = self.session.exec(statement).first()
        return result is not None

    def create_author_profile(self):
        statement = select(User).where(User.public_id == self.current_user.sub)
        user = self.session.exec(statement).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        statement = select(AuthorProfile).where(
            AuthorProfile.user_public_id == self.current_user.sub
        )
        existing_profile = self.session.exec(statement).first()

        if existing_profile:
            return existing_profile

        if not user.full_name or not user.contact or not user.birth_date:
            raise HTTPException(
                status_code=400,
                detail="Incomplete user details to create author profile",
            )
        handle = self.generate_unique_handle(user.full_name)
        author_profile = AuthorProfile(
            user_public_id=self.current_user.sub,
            name=user.full_name,
            contact=user.contact,
            birth_date=user.birth_date,
            handle=handle
        )

        self.session.add(author_profile)
        # self.session.commit()
        self.session.flush()

        return author_profile

    async def upload_file_get_url(
        self,
        bucket_name: UserBuckets,
        path: str,
        file: bytes,
        file_options: dict = {"content-type": "auto"},
    ) -> str:
        # choose correct bucket
        bucket = (
            self.public_bucket
            if bucket_name == UserBuckets.PUBLIC_ASSETS
            else self.private_bucket
        )

        # upload the file
        file_options.update({"upsert": "true"}) #  Allow overwrite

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


    async def update_author_profile(
        self,
        data: UpdateAuthorProfile,
        profile_picture: UploadFile = File(None),
        cover_photo: UploadFile = File(None),
    ):
        statement = select(AuthorProfile).where(
            AuthorProfile.user_public_id == self.current_user.sub
        )

        author = self.session.exec(statement).first()

        if not author:
            raise HTTPException(status_code=404, detail="Author not found")
    
        if data.name:
            author.name = data.name
            user = self.session.exec(select(User).where(User.public_id == author.user_public_id)).first()
            if user: user.full_name = data.name
  
        if data.handle:
            author.handle = data.handle

        if data.birth_date:
            author.birth_date = data.birth_date
        
        user_public_id = self.current_user.sub
        storage_path = f"users/{user_public_id}/author"
        
        get_file_extension = lambda filename: (
            filename.split(".")[-1] if "." in filename else ""
        )
        

        if cover_photo and data.cover_photo_name:
            cover_file: bytes = await cover_photo.read()
            cover_extension = get_file_extension(data.cover_photo_name)

            cover_url = await self.upload_file_get_url(
                path=f"{storage_path}/profile/cover.{cover_extension}",
                file=cover_file,
                bucket_name=UserBuckets.PUBLIC_ASSETS,
            )

            author.cover_photo = str(cover_url)

        if profile_picture and data.profile_picture_name:
            avatar_file: bytes = await profile_picture.read()
            avatar_extension = get_file_extension(data.profile_picture_name)
            avatar_url = await self.upload_file_get_url(
                path=f"{storage_path}/profile/avatar.{avatar_extension}",
                file=avatar_file,
                bucket_name=UserBuckets.PUBLIC_ASSETS,
            )

            author.profile_picture = str(avatar_url)

        if data.short_bio:
            author.short_bio = data.short_bio
        if data.location:
            author.location = data.location
        if data.expertise_area:
            author.expertise_area = data.expertise_area
        if data.about_self:
            author.about_self = data.about_self
        if data.social_links:
            author.social_links = data.social_links

        # if data.interested_topic_ids:
        #     from ..topics.service import TopicService

        #     TopicService(
        #         db_session=self.session,
        #         current_user=self.current_user,
        #         cookies=self.cookies,
        #     ).update_user_topics(topics=data.interested_topic_ids)

        self.session.add(author)
        self.session.commit()
        self.session.refresh(author)
        return author

    async def follow_author(self, author_public_id: UUID):

        statement = select(AuthorProfile).where(
            AuthorProfile.public_id == author_public_id
        )
        author = self.session.exec(statement).first()

        if not author:
            raise HTTPException(status_code=404, detail="Author not found")
        
        # Ensure that a user cannot follow themselves
        if author.user_public_id == self.current_user.sub:
            raise HTTPException(status_code=400, detail="You cannot follow yourself")

        statement = select(AuthorFollower).where(
            (AuthorFollower.author_public_id == author_public_id)
            & (AuthorFollower.user_public_id == self.current_user.sub)
        )
        existing_follow = self.session.exec(statement).first()

        if existing_follow:
            return existing_follow

        new_follow = AuthorFollower(
            author_public_id=author_public_id,
            user_public_id=self.current_user.sub,
        )
        self.session.add(new_follow)
        self.session.commit()
        self.session.refresh(new_follow)
        return new_follow
    
    async def unfollow_author(self, author_public_id: UUID):
        statement = select(AuthorFollower).where(
            (AuthorFollower.author_public_id == author_public_id)
            & (AuthorFollower.user_public_id == self.current_user.sub)
        )
        existing_follow = self.session.exec(statement).first()

        if not existing_follow:
            raise HTTPException(status_code=404, detail="Follow relationship not found")

        self.session.delete(existing_follow)
        self.session.commit()
        return {"detail": "Successfully unfollowed the author"}
    
    async def get_authors_followed_by_user(self, user_public_id: UUID, limit: int = 10, offset: int = 0,):
        statement = select(AuthorFollower).where(
            AuthorFollower.user_public_id == user_public_id
        ).limit(limit).offset(offset)
        follows = self.session.exec(statement).all()
        author_ids = [follow.author_public_id for follow in follows]

        if not author_ids:
            return []

        authors_statement = select(AuthorProfile).where(
            col(AuthorProfile.public_id).in_(author_ids)
        )
        authors = self.session.exec(authors_statement).all()
        return authors
    
    async def get_author_followers_count(self, author_public_id: UUID):
        statement = select(AuthorFollower).where(
            AuthorFollower.author_public_id == author_public_id
        )
        followers = self.session.exec(statement).all()
        count = len(followers)
        return {"author_public_id": author_public_id, "followers_count": count}
    async def get_authors_to_follow(self, limit: int = 10, offset: int = 0):
        user_id = self.current_user.sub if self.current_user else uuid.uuid4()

        followers_count_subq = (
            select(
                AuthorFollower.author_public_id,
                func.count(AuthorFollower.id).label("followers_count")
            )
            .group_by(AuthorFollower.author_public_id)
            .subquery()
        )

        books_count_subq = (
            select(
                Book.author_public_id,
                func.count(Book.id).label("books_count")
            )
            .group_by(Book.author_public_id)
            .subquery()
        )

        statement = (
            select(
                AuthorProfile,
                followers_count_subq.c.followers_count,
                books_count_subq.c.books_count,
            )
            .where(AuthorProfile.user_public_id != user_id)
            .join(
                followers_count_subq,
                followers_count_subq.c.author_public_id == AuthorProfile.public_id,
                isouter=True,
            )
            .join(
                books_count_subq,
                books_count_subq.c.author_public_id == AuthorProfile.public_id,
                isouter=True,
            )
            .limit(limit)
            .offset(offset)
        )

        rows = self.session.exec(statement).all()
        if not rows:
            raise HTTPException(status_code=404, detail="No authors found")

        authors_with_counts = []
        for author, followers_count, books_count in rows:
            author_dict = author.model_dump()  # SQLModel + Pydantic v2

            author_dict["followers_count"] = int(followers_count or 0)
            author_dict["books_count"] = int(books_count or 0)

            authors_with_counts.append(author_dict)

        return authors_with_counts

    def is_following_book(self, book_public_id: UUID) -> bool:
        statement = (
            select(BookFollower)
            .where(
                BookFollower.book_public_id == book_public_id,
                BookFollower.user_public_id == self.current_user.sub,
            )
        )
        result = self.session.exec(statement).first()
        return result is not None

    async def get_author_books(self, author_handle: str, limit: int = 10, offset: int = 0):
        # Fetch author by handle
        author = self.session.exec(
            select(AuthorProfile).where(AuthorProfile.handle == author_handle)
        ).first()

        if not author:
            raise HTTPException(status_code=404, detail="Author not found")

        # Fetch author's books (with related data)
        statement = (
            select(Book)
            .where(Book.author_public_id == author.public_id)
            .options(
                selectinload(Book.comments),
                selectinload(Book.topics),
                selectinload(Book.followers)
            )
            .limit(limit)
            .offset(offset)
        )

        books = self.session.exec(statement).all()

        # Enrich data for API response
        result = []
        for book in books:
            book_dict = book.model_dump()  # converts SQLModel → dict
            book_dict["can_follow"] = True
            book_dict["is_following"] = False

            if self.current_user:
                book_dict["can_follow"] = self.current_user.sub != book.user_public_id
                book_dict["is_following"] = self.is_following_book(book.public_id)

            # topics from relationship
            book_dict["topics"] = [topic.name for topic in book.topics]

            # custom_topics stored as JSON list of dicts
            book_dict["custom_topics"] = [
                topic.get("name") for topic in book.custom_topics
            ] if book.custom_topics else []

            # followers count
            book_dict["followers_count"] = len(book.followers)

            # comment count or objects if you want
            book_dict["comments_count"] = len(book.comments)

            result.append(book_dict)

        return result

    async def get_book_by_author_and_slug(self, author_handle: str, book_slug: str):
        # Find the author first
        author = self.session.exec(
            select(AuthorProfile).where(AuthorProfile.handle == author_handle)
        ).first()

        if not author:
            raise HTTPException(status_code=404, detail="Author not found")

        # Now select the book belonging to this author using slug
        statement = (
            select(Book)
            .where(
                Book.author_public_id == author.public_id,
                Book.slug == book_slug
            )
            .options(
                selectinload(Book.comments),
                selectinload(Book.topics),
                selectinload(Book.followers)
            )
        )

        book = self.session.exec(statement).first()

        if not book:
            raise HTTPException(status_code=404, detail="Book not found")

        # Convert to dict
        book_dict = book.model_dump()

        # Follow state defaults
        book_dict["can_follow"] = True
        book_dict["is_following"] = False

        # Apply user follow logic if authenticated
        if self.current_user:
            book_dict["can_follow"] = self.current_user.sub != book.user_public_id
            book_dict["is_following"] = self.is_following_book(book.public_id)

        # topics (relationship)
        book_dict["topics"] = [topic.name for topic in book.topics]

        # custom topics from JSON list
        book_dict["custom_topics"] = [
            t.get("name") for t in book.custom_topics
        ] if book.custom_topics else []

        # counts
        book_dict["followers_count"] = len(book.followers)
        book_dict["comments_count"] = len(book.comments)

        return book_dict
    
    async def get_book_comments_by_author_and_slug(self, author_handle: str, book_slug: str):
        # Find the author first
        author = self.session.exec(
            select(AuthorProfile).where(AuthorProfile.handle == author_handle)
        ).first()

        if not author:
            raise HTTPException(status_code=404, detail="Author not found")

        # Now select the book belonging to this author using slug
        statement = (
            select(Book)
            .where(
                Book.author_public_id == author.public_id,
                Book.slug == book_slug
            )
            .options(
                selectinload(Book.comments)
            )
        )

        book = self.session.exec(statement).first()

        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        
        

        # Return comments
        return book.comments
    
    async def get_current_author(self):
        statement = select(AuthorProfile).where(
            AuthorProfile.user_public_id == self.current_user.sub #user_public_id
        )
        author = self.session.exec(statement).first()

        if not author:
            raise HTTPException(status_code=404, detail="Author not found")
        return author