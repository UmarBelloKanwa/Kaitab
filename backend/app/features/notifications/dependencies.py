from fastapi import Depends
from sqlmodel import Session
from typing import Annotated
from .service import NotificationService
from app.core.dependencies import get_session
from ..auth.dependencies import get_user_cookies, get_ws_user_cookies
from ..auth.schemas import CurrentUser, UserCookies
from dataclasses import dataclass


def get_db_session(
    db_session: Annotated[Session, Depends(get_session)],
    user_cookies: Annotated[list, Depends(get_user_cookies)],
) -> NotificationService:
    current_user: CurrentUser = user_cookies[0]
    cookies: UserCookies = user_cookies[1]
    return NotificationService(db_session, current_user, cookies)


def get_ws_db_session(
    db_session: Annotated[Session, Depends(get_session)],
    user_cookies: Annotated[list, Depends(get_ws_user_cookies)],
) -> NotificationService:
    current_user: CurrentUser = user_cookies[0]
    cookies: UserCookies = user_cookies[1]
    return NotificationService(db_session, current_user, cookies)
