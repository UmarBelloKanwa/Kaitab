from fastapi import Depends, Request, HTTPException, status, WebSocket
from sqlmodel import Session
from typing import Annotated, List
from .service import AuthService
from app.core.dependencies import get_session
from .schemas import AuthCookies, UserCookies, CurrentUser
from .utils import decode_access_token
from fastapi.exceptions import WebSocketException


def get_cookies(request: Request) -> AuthCookies:
    return AuthCookies(**request.cookies)


def get_db_session(
    db_session: Annotated[Session, Depends(get_session)],
    auth_cookies: Annotated[AuthCookies, Depends(get_cookies)],
) -> AuthService:
    return AuthService(db_session, auth_cookies)


def get_user_cookies(request: Request) -> List:
    access_token = request.cookies.get("access_token")
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized request"
        )
    current_user: CurrentUser = decode_access_token(access_token)
    return [current_user, UserCookies(**request.cookies)]


# def get_ws_cookies(websocket: WebSocket) -> AuthCookies:
#     return AuthCookies(**websocket.cookies)


# def get_ws_db_session(
#     db_session: Annotated[Session, Depends(get_session)],
#     auth_cookies: Annotated[AuthCookies, Depends(get_ws_cookies)],
# ) -> AuthService:
#     return AuthService(db_session, auth_cookies)


async def get_ws_user_cookies(websocket: WebSocket) -> List:
    access_token = websocket.cookies.get("access_token")
    if not access_token:
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION)

    current_user: CurrentUser = decode_access_token(access_token)
    return [current_user, UserCookies(**websocket.cookies)]
