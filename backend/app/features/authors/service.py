from fastapi import HTTPException, UploadFile, File
from sqlmodel import Session, select, col
from ..auth.schemas import CurrentUser, UserCookies
from .schemas import UpdateAuthorProfile
from ..users.models import (
    User,
    # Profession
)
from .models import AuthorProfile, AuthorFollower
from app.core.database import supabase
from pydantic import HttpUrl, TypeAdapter
from typing import Literal
from uuid import UUID


class AuthorService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser | None, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

        if not supabase:
            raise ValueError("An internal error occured")

        self.bucket = supabase.storage.from_("authors")

    def get_author(self):
        statement = select(AuthorProfile).where(
            AuthorProfile.public_id == self.current_user.sub
        )
        author = self.session.exec(statement).first()
        return author

    def create_author_profile(self):
        statement = select(User).where(User.public_id == self.current_user.sub)
        user = self.session.exec(statement).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        statement = select(AuthorProfile).where(
            AuthorProfile.public_id == self.current_user.sub
        )
        existing_profile = self.session.exec(statement).first()

        if existing_profile:
            raise HTTPException(status_code=400, detail="Author profile already exists")

        if not user.full_name or not user.contact or not user.birth_date:
            raise HTTPException(
                status_code=400,
                detail="Incomplete user details to create author profile",
            )

        author_profile = AuthorProfile(
            user_public_id=self.current_user.sub,
            name=user.full_name,
            contact=user.contact,
            birth_date=user.birth_date,
        )

        self.session.add(author_profile)
        # self.session.commit()
        self.session.flush()

        return author_profile

    # def get_all_professions(self):
    #     return self.session.exec(select(Profession)).all()

    async def get_author_profile(self, author_public_id: UUID | None = None):
        id = author_public_id or self.current_user.sub
        select_user = select(AuthorProfile).where(AuthorProfile.public_id == id)
        user = self.session.exec(select_user).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    async def upload_file_get_url(
        self,
        file_type: Literal["cover", "profile"],
        file_name: str,
        file: bytes,
        file_options={"content-type": "auto"},
    ) -> HttpUrl:

        file_extension = file_name.split(".")[-1] if "." in file_name else ""
        storage_path = f"{self.current_user.sub}/{file_type}{file_extension}"

        res = self.bucket.upload(
            path=storage_path,
            file=file,
            file_options=file_options,
        )
        if not res:
            raise Exception("Upload failed, please try again")

        url_str = self.bucket.get_public_url(storage_path)
        public_url: HttpUrl = TypeAdapter(HttpUrl).validate_python(url_str)
        return public_url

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

        if profile_picture and data.profile_picture_name:
            file: bytes = await profile_picture.read()
            picture_url = await self.upload_file_get_url(
                file=file, file_type="profile", file_name=data.profile_picture_name
            )
            author.profile_picture = str(picture_url)

        if cover_photo and data.cover_photo_name:
            file: bytes = await cover_photo.read()
            picture_url = await self.upload_file_get_url(
                file=file, file_type="cover", file_name=data.cover_photo_name
            )
            author.cover_photo = str(picture_url)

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

        if data.interested_topic_ids:
            from ..topics.service import TopicService

            TopicService(
                db_session=self.session,
                current_user=self.current_user,
                cookies=self.cookies,
            ).update_user_topics(topics=data.interested_topic_ids)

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
        statement = select(AuthorProfile).where(
            AuthorProfile.user_public_id != self.current_user.sub
        ).limit(limit).offset(offset)
        authors = self.session.exec(statement).all()
        if not authors:
            raise HTTPException(status_code=404, detail="No authors found")
        return authors