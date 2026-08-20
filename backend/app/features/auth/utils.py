from datetime import datetime, timedelta, timezone
import random
from typing import Union, Any, Dict, Any
import jwt
from passlib.context import CryptContext
from app.core.config import ALGORITHM, JWT_REFRESH_SECRET_KEY, JWT_SECRET_KEY, IS_PRODUCTION
from fastapi import HTTPException, status
from .schemas import AuthFlowPayload, CurrentUser
from app.core.database import redis
import secrets

AUTH_FLOW_EXPIRES_MINUTES = 120  # 2 hours
ACCESS_TOKEN_EXPIRE_MINUTES = 60  # 60 minutes (1 hour)
REFRESH_TOKEN_EXPIRE_DAYS = 30  # 30 days
REFRESH_TOKEN_EXPIRE_MINUTES = 60 * 24 * REFRESH_TOKEN_EXPIRE_DAYS  # 30 days

COOKIE_DOMAIN = (
    ".feedple.com"
    if IS_PRODUCTION
    else ".lvh.me"
)


def get_cookie_domain(request=None) -> str | None:
    """Return the cookie domain appropriate for the requesting origin.

    On feedple.com (and its subdomains) we set domain=.feedple.com so the
    cookie is shared across subdomains.  For any other origin (e.g.
    feedple.vercel.app) we return None so the browser defaults the cookie
    to the exact request host.
    """
    if request is not None:
        origin = request.headers.get("origin") or ""
        if origin and not origin.endswith(".feedple.com") and not origin.endswith("feedple.com"):
            return None
    return COOKIE_DOMAIN


pwd_context = CryptContext(schemes=["bcrypt"])


def auth_jwt_dict(
    max_age: int,
    jwt: str,
    expire = None,
    key: str = "auth_flow",
    domain: str | None = COOKIE_DOMAIN,
):
    expires_at = expire or datetime.now(timezone.utc) + timedelta(minutes=max_age)

    cookie = {
        "key": key,
        "value": jwt,
        "httponly": True,
        "secure": IS_PRODUCTION,  # False for local development
        "samesite": "lax",  # for multi access
        "path": "/",
        "max_age": max_age * 60,  # in seconds
        "expires": expires_at,
    }
    if domain is not None:
        cookie["domain"] = domain
    return cookie


# Auth flow token
def create_auth_flow_token(
    payload: Dict[str, Any],
    domain: str | None = COOKIE_DOMAIN,
) -> dict:
    expiration = datetime.utcnow() + timedelta(minutes=AUTH_FLOW_EXPIRES_MINUTES)
    payload.update({"exp": expiration})

    token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=ALGORITHM)

    # PyJWT 2.x returns a string; in older versions, decode manually
    if isinstance(token, bytes):
        return auth_jwt_dict(
            max_age=AUTH_FLOW_EXPIRES_MINUTES,
            jwt=token.decode("utf-8"),
            key="auth_flow",
            domain=domain,
        )
    return auth_jwt_dict(max_age=AUTH_FLOW_EXPIRES_MINUTES, jwt=token, key="auth_flow", domain=domain)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


# Access Token
def create_access_token(subject: Union[str, Any], domain: str | None = COOKIE_DOMAIN) -> dict:
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {
        "exp": expire,
        "sub": str(subject),
    }
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=ALGORITHM)
    return auth_jwt_dict(
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES, jwt=encoded_jwt, key="access_token", domain=domain
    )


# Refresh token
def generate_refresh_token(domain: str | None = COOKIE_DOMAIN) -> dict:
    expire = datetime.now(timezone.utc) + timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES)

    # Generate a secure random token
    token = secrets.token_urlsafe(64)

    return auth_jwt_dict(
        max_age=REFRESH_TOKEN_EXPIRE_MINUTES, jwt=token, key="refresh_token", expire=expire, domain=domain
    )

def token_to_cookie(token: str, domain: str | None = COOKIE_DOMAIN) -> dict:
    expire = datetime.now(timezone.utc) + timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES)
     
    return auth_jwt_dict(
        max_age=REFRESH_TOKEN_EXPIRE_MINUTES, jwt=token, key="refresh_token", expire=expire, domain=domain
    )


def decode_jwt(token: str, secret=JWT_SECRET_KEY):
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No token provided. Please log in.",
        )
    try:
        return jwt.decode(token, secret, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired. Please log in again.",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token. Please log in again.",
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not verify session. Please log in.",
        )


err = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized request"
)


def decode_auth_flow_jwt(token: str | None) -> AuthFlowPayload:
    if not token:
        raise err
    token_dict = decode_jwt(token)
    if not token_dict or "next_step" not in token_dict:
        raise err
    return AuthFlowPayload(**token_dict)


def decode_access_token(token: str | None) -> CurrentUser:
    if not token:
        raise err
    token_dict = decode_jwt(token)
    if not token_dict or "sub" not in token_dict:
        raise err
    return CurrentUser(**token_dict)


def decode_refresh_token(token: str):
    if not token:
        raise err

    payload = decode_jwt(token=token, secret=JWT_REFRESH_SECRET_KEY)
    return payload


def generate_otp(length=6):
    otp = "".join(str(random.randint(0, 9)) for _ in range(length))
    hashed_otp = hash_password(otp)
    return otp, hashed_otp

  
def store_otp(of: str, sub: str, ex=300): # 5min
    key =f"{of}-otp:{sub}"
    num_otp, hashed_otp = generate_otp()
    redis.set(key, hashed_otp, ex=300) # 5 min.
    return num_otp
    
def verify_otp(of: str, sub:str, code: str):    
    key =f"{of}-otp:{sub}"
    stored_hash = redis.get(key)
    if not stored_hash:
        raise HTTPException(status_code=400, detail="OTP expired")
    
    if not verify_password(plain_password=code, hashed_password=stored_hash):
        raise HTTPException(status_code=400, detail="Invalid OTP")

    # OTP verified
    redis.delete(key)
    return True
