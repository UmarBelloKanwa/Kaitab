from datetime import datetime, timedelta, timezone
import random
from typing import Union, Any, Optional, Dict, Any
import jwt
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext
from .config import ALGORITHM, JWT_REFRESH_SECRET_KEY, JWT_SECRET_KEY
from fastapi import HTTPException, status
from .schemas import AuthFlowPayload, CurrentUser
from .config import IS_PRODUCTION
from .constants import IsProfileCompleted

ACCESS_TOKEN_EXPIRE_MINUTES = 2 * 60  # 2 hours
REFRESH_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

pwd_context = CryptContext(schemes=["bcrypt"])


def auth_jwt_dict(jwt: str, key: str = "auth_flow"):
    return {
        "key": key,
        "value": jwt,
        "httponly": True,
        "secure": IS_PRODUCTION,  # False for local development
        "domain": "localhost",
        "samesite": "strict",
        "path": "/",
    }


def create_jwt_token(
    payload: Dict[str, Any],
    key: str,
    expires_in_minutes: int = 30,
) -> dict:
    expiration = datetime.utcnow() + timedelta(minutes=expires_in_minutes)
    payload.update({"exp": expiration})

    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=ALGORITHM)

    # PyJWT 2.x returns a string; in older versions, decode manually
    if isinstance(token, bytes):
        return auth_jwt_dict(token.decode("utf-8"), key)
    return auth_jwt_dict(token, key)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(
    subject: Union[str, Any], is_profile_completed: IsProfileCompleted
) -> dict:
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {
        "exp": expire,
        "sub": str(subject),
        "is_profile_completed": str(is_profile_completed),
    }
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=ALGORITHM)
    return auth_jwt_dict(encoded_jwt, key="access_token")


def create_refresh_token(
    subject: Union[str, Any], expires_delta: Optional[timedelta] = None
) -> dict:
    if expires_delta is not None:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES)

    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, JWT_REFRESH_SECRET_KEY, algorithm=ALGORITHM)
    return auth_jwt_dict(encoded_jwt, key="refresh_token")


def decode_jwt(token: str):
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session, an unexpected error occured",
        )
    try:
        return jwt.decode(token, JWT_SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Time out, Session expired, Please Log in",
        )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session, an unexpected error occured",
        )

    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session, an unexpected error occured",
        )


err = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized request"
)


def decode_auth_flow_jwt(token: str | None) -> AuthFlowPayload:
    if not token:
        raise err
    token_dict = decode_jwt(token)
    if not token_dict or "step" not in token_dict:
        raise err
    return AuthFlowPayload(**token_dict)


def decode_access_token(token: str | None) -> CurrentUser:
    if not token:
        raise err
    token_dict = decode_jwt(token)
    if not token_dict or "sub" not in token_dict:
        raise err
    return CurrentUser(**token_dict)


def generate_otp(length=6):
    otp = "".join(str(random.randint(0, 9)) for _ in range(length))
    hashed_otp = hash_password(otp)
    return otp, hashed_otp
