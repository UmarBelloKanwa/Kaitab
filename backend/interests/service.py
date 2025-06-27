from fastapi import HTTPException, status
from sqlmodel import Session, select, col
from ..auth.schemas import CurrentUser, UserCookies
from ..users.models import User
from .models import Interest, UserInterestLink
from ..auth import utils

class InterestService:
    def __init__(self, db_session: Session, current_user: CurrentUser, cookies: UserCookies) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies
    
    def search_user_interests(self, query: str | None = None):
        statement = select(Interest)
        if query:
            statement = statement.where(col(Interest.name).contains(query))
        results = self.session.exec(statement).all()
        return results

    def add_user_interests(self, interest_ids: list[int]):
        user = self.session.exec(
            select(User).where(User.id == self.current_user.sub)
        ).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        for interest_id in interest_ids:
            exists = self.session.exec(
                select(UserInterestLink).where(
                    UserInterestLink.user_id == user.id,
                    UserInterestLink.interest_id == interest_id
                )
            ).first()
            if not exists:
                link = UserInterestLink(user_id=user.id, interest_id=interest_id)
                self.session.add(link)

        self.session.commit()
        self.session.refresh(user)
        
        access_token = utils.create_access_token(subject=user.public_id, is_profile_completed="true")
        return user, access_token