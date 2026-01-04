from fastapi import Depends, Request
from sqlmodel import Session
from typing import Annotated, List
from .service import SubscriptionService
from app.core.dependencies import get_session
from ..auth.dependencies import get_user_cookies
from ..auth.schemas import CurrentUser, UserCookies


def get_db_session(
    request: Request,
    db_session: Annotated[Session, Depends(get_session)],
    user_cookies: Annotated[List, Depends(get_user_cookies)],
) -> SubscriptionService:
    current_user: CurrentUser = user_cookies[0]
    cookies: UserCookies = user_cookies[1]
    return SubscriptionService(db_session, current_user, cookies)
