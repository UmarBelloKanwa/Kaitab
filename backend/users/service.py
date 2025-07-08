from fastapi import HTTPException, status
from sqlmodel import Session, select, col
from ..auth.schemas import CurrentUser, UserCookies
from .schemas import UserInfo
from .models import User, Profession
from ..auth import utils


class UserService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

    def get_all_professions(self):
        return self.session.exec(select(Profession)).all()

    def store_user_info(self, data: UserInfo):
        error = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized request"
        )

        professions = self.session.exec(
            select(Profession).where(col(Profession.id).in_(data.profession_ids))
        ).all()

        professions = list(professions)

        if len(professions) != len(data.profession_ids):
            raise HTTPException(status_code=400, detail="Invalid profession")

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
        user.professions = professions

        self.session.commit()
        self.session.refresh(user)

        access_token = utils.create_access_token(
            subject=user.public_id, is_profile_completed="yet"
        )

        return user, access_token
