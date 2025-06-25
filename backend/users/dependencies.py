from fastapi import Depends, Request
from sqlmodel import Session
from typing import Annotated, List
from .service import UserService
from ..dependencies import get_session 
from ..auth.dependencies import get_cookies
from ..auth.schemas import CurrentUser, UserCookies

def get_auth(
    db_session: Annotated[Session, Depends(get_session)],
    all_cookies: Annotated[List, Depends(get_cookies)]
) -> UserService:
    current_user: CurrentUser = all_cookies[0]
    cookies: UserCookies = all_cookies[1]
    return UserService(db_session, current_user, cookies)
