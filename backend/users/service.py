from fastapi import HTTPException, status
from sqlmodel import Session, select
from ..auth.schemas import CurrentUser, UserCookies
from .schemas import UserInfo
from .models import User

class UserService:
    def __init__(self, db_session: Session, current_user: CurrentUser, cookies: UserCookies) -> None:
        self.session = db_session
        self.current_user = current_user
        self.cookies = cookies
    
    def store_user_info(self, data: UserInfo):
        error = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized request"
        )
        
        if (not self.cookies 
            or not self.cookies.access_token
            or not self.current_user.sub
        ): raise error
                
        user_statement = select(User).where(User.public_id == self.current_user.sub) # of user
        user = self.session.exec(user_statement).first()
        
        if user is None: raise ValueError("User not found.")
        if user.is_profile_complete: raise error
        
        user.full_name = data.full_name
        user.birth_date = data.birth_date
        user.role = data.role
        user.interests = data.interests
        
        self.session.commit()
        self.session.refresh(user)
        
        return user