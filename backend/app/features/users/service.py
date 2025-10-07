from fastapi import HTTPException, status, UploadFile, File
from sqlmodel import Session, select, col
from ..auth.schemas import CurrentUser, UserCookies
from .schemas import UserInfo
from .models import (
    User,
    # Profession
)
from ..auth import utils
from ..notifications.service import NotificationService
from app.core.database import supabase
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
