from fastapi import Depends
from sqlmodel import Session

from .service import AuthService
from ..dependencies import get_session 

def get_auth(db_session: Session = Depends(get_session)) -> AuthService:
    return AuthService(db_session)
