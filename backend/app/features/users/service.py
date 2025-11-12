from fastapi import HTTPException, status, UploadFile, File
from sqlmodel import Session, select, col
from ..auth.schemas import CurrentUser, UserCookies, UserInCreate
from .schemas import UserInfo, UserProfileResponse
from .models import (
    User,
    # Profession
)
from ..notifications.service import NotificationService
from app.core.database import supabase
from uuid import UUID
from ..topics.service import TopicService
from ..authors.service import AuthorService


class UserService:
    def __init__(
        self, db_session: Session, current_user: CurrentUser | None, cookies: UserCookies
    ) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies

        if not supabase:
            raise ValueError("An internal error occured")

        self.bucket = supabase.storage.from_("users")

    async def create_user(self, data: UserInCreate) -> User:
        
        user = User(
            full_name=data.full_name,
            birth_date=data.birth_date,
            contact=data.email,
            hashed_password=data.hashed_password
        )

        topic_service = TopicService(
            db_session=self.session, 
            current_user=self.current_user, 
            cookies=self.cookies,
        )

        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)

        topic_service.add_user_topics(topics=data.topics, user_public_id=user.public_id)

        notification = NotificationService(
            db_session=self.session,
            current_user=self.current_user,
            cookies=self.cookies,
        )

        await notification.create_notification(
            user_public_id=user.public_id,
            title="Feedple",
            message="Welcome to Feedple!",
            payload=[
                {"type": "text", "value": "Where books are living minds"}
            ],
        )

        return user

    async def store_user_info(self, data: UserInfo):
        error = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized request"
        )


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

        notification = NotificationService(
            db_session=self.session,
            current_user=self.current_user,
            cookies=self.cookies,
        )

        await notification.create_notification(
            title="Feedple",
            message="Welcome to Feedple! 🎉",
            payload=[
                {"type": "text", "value": "Publish and Learn books in modern way."}
            ],
        )

        return user

    async def get_user_profile(self) -> UserProfileResponse:
        public_user_id = self.current_user.sub
        
        select_user = select(User).where(User.public_id == public_user_id)
        user = self.session.exec(select_user).first()
       
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        a_user = UserProfileResponse(
            full_name=user.full_name,
            name=user.full_name,
            contact=user.contact,
            birth_date=user.birth_date,
            public_id=str(user.public_id),
            is_author=False
        )

        author_service = AuthorService(
            db_session=self.session,
            current_user=self.current_user,
            cookies=self.cookies,
        )
        
        # Check author profile exists
        try:
            author = await author_service.get_current_author()
            if author:
                a_user.is_author = True
                a_user.author = author
        except:
            return a_user
        
        return a_user
