from fastapi import Depends, Request
from sqlmodel import Session
from typing import Annotated
from .service import AuthService
from ..dependencies import get_session 
from .schemas import AuthCookies

def get_auth_cookies(request: Request) -> AuthCookies:
    return AuthCookies(**request.cookies)  

def get_auth(
    db_session: Annotated[Session, Depends(get_session)],
    auth_cookies: Annotated[AuthCookies, Depends(get_auth_cookies)]
) -> AuthService:
    return AuthService(db_session, auth_cookies)
