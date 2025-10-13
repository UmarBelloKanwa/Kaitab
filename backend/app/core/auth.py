from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from app.features.auth.utils import decode_access_token
from .config import ALGORITHM, JWT_REFRESH_SECRET_KEY, JWT_SECRET_KEY
import jwt

class AuthMiddleware(BaseHTTPMiddleware):
  async def dispatch(self, request: Request, call_next):
    token = request.cookies.get("access_token")
    request.state.user = None

    if token:
        try:
           payload = decode_access_token(token)
           request.state.user = payload
        except jwt.PyJWTError:
            # Optional: ignore or return 401 for protected routes only
            request.state.user = None

    response = await call_next(request)

    return response

def get_user(request: Request):
    user = getattr(request.state, "user", None)
    if not user:
        token = request.cookies.get("access_token")
        user = decode_access_token(token)
    return user
