from fastapi import HTTPException, status, UploadFile, File
from sqlmodel import Session, select, col
from ..auth.schemas import CurrentUser, UserCookies
from .schemas import UserInfo, UpdateUserProfile
from .models import (
    User, 
    # Profession
)
from ..auth import utils
from ..notifications.service import NotificationService
from app.core.database import supabase
from pydantic import HttpUrl, TypeAdapter
from typing import Literal
from uuid import UUID


class UserService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

        if not supabase:
            raise ValueError("An internal error occured")

        self.bucket = supabase.storage.from_("users")

    # def get_all_professions(self):
    #     return self.session.exec(select(Profession)).all()

    async def store_user_info(self, data: UserInfo):
        error = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized request"
        )

        # professions = self.session.exec(
        #     select(Profession).where(col(Profession.id).in_(data.profession_ids))
        # ).all()

        # professions = list(professions)

        # if len(professions) != len(data.profession_ids):
        #     raise HTTPException(status_code=400, detail="Invalid profession")

        user_statement = select(User).where(
            User.public_id == self.current_user.sub
        )  # of user
        user = self.session.exec(user_statement).first()

        if user is None:
            raise ValueError("User not found.")
        if user.is_profile_complete == "yet":
            raise error
        if user.is_profile_complete == "true":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User infomation has already been taken",
            )

        user.full_name = data.full_name
        user.birth_date = data.birth_date
        # user.professions = professions

        self.session.commit()
        self.session.refresh(user)

        access_token = utils.create_access_token(
            subject=user.public_id, is_profile_completed="yet"
        )

        notification = NotificationService(
            db_session=self.session,
            current_user=self.current_user,
            cookies=self.cookies,
        )

        await notification.create_notification(
            title="Kaitab",
            message="Welcome to Kaitab! 🎉",
            payload=[
                {"type": "text", "value": "Publish and Learn books in modern way."}
            ],
        )

        return user, access_token

    async def get_user_profile(self, user_public_id: UUID | None = None):
        id = user_public_id or self.current_user.sub
        select_user = select(User).where(User.public_id == id)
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

    async def update_user_profile(
        self,
        data: UpdateUserProfile,
        profile_picture: UploadFile = File(None),
        cover_photo: UploadFile = File(None),
    ):
        statement = select(User).where(
            User.public_id == self.current_user.sub
        )  # of user

        user = self.session.exec(statement).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if profile_picture and data.profile_picture_name:
            file: bytes = await profile_picture.read()
            picture_url = await self.upload_file_get_url(
                file=file, file_type="profile", file_name=data.profile_picture_name
            )
            user.profile_picture = picture_url

        if cover_photo and data.cover_photo_name:
            file: bytes = await cover_photo.read()
            picture_url = await self.upload_file_get_url(
                file=file, file_type="cover", file_name=data.cover_photo_name
            )
            user.cover_photo = picture_url

        if data.short_bio:
            user.short_bio = data.short_bio
        if data.location:
            user.location = data.location
        if data.expertise_area:
            user.expertise_area = data.expertise_area
        if data.about_self:
            user.about_self = data.about_self
        if data.social_links:
            user.social_links = data.social_links

        if data.interested_topic_ids:
            from ..topics.service import TopicService

            TopicService(
                db_session=self.session,
                current_user=self.current_user,
                cookies=self.cookies,
            ).update_user_topics(topics=data.interested_topic_ids)

        # if data.user_profession:
        #     professions = self.session.exec(
        #         select(Profession).where(col(Profession.id).in_(data.user_profession))
        #     ).all()

        #     professions = list(professions)

        #     if len(professions) != len(data.user_profession):
        #         raise HTTPException(status_code=400, detail="Invalid profession")
        #     user.professions = professions

        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user
