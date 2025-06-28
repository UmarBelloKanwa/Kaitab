from fastapi import HTTPException, status
from sqlmodel import Session, select, col
from collections import defaultdict
from ..auth.schemas import CurrentUser, UserCookies
from ..users.models import User
from .models import Interest, UserInterestLink, Category
from ..auth import utils
from .schemas import AddInterest

class InterestService:
    def __init__(self, db_session: Session, current_user: CurrentUser, cookies: UserCookies) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies
    
    def search_user_interests(self, query: str | None = None) -> dict[str, list[dict]]:
        statement = select(Interest, Category).join(Category)
        if query:
            statement = statement.where(col(Interest.name).contains(query))
        results = self.session.exec(statement).all()
        
         # Group by category name
        grouped = defaultdict(list)
        for interest, category in results:
            grouped[category.name].append({
                "id": interest.id,
                "name": interest.name,
                "category_id": interest.category_id
            })

        return dict(grouped)

    def add_user_interests(self, data: AddInterest):
        user = self.session.exec(
            select(User).where(User.public_id == self.current_user.sub)
        ).first()
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        for interest in data.interests:
            exists = self.session.exec(
                select(UserInterestLink).where(
                    UserInterestLink.user_id == user.id,
                    UserInterestLink.interest_id == interest.id
                )
            ).first()
            
            if not exists:
                link = UserInterestLink(user_id=user.id, interest_id=interest.id)
                self.session.add(link)

        self.session.commit()
        self.session.refresh(user)
        
        access_token = utils.create_access_token(subject=user.public_id, is_profile_completed="true")
        return user, access_token