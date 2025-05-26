from datetime import datetime, timedelta, timezone
import random
from typing import Union, Any
import jwt
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext
from .config import ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_MINUTES, ALGORITHM, JWT_REFRESH_SECRET_KEY, JWT_SECRET_KEY

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password:str, hashed_password:str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def hash_password(password:str) -> str:
    return pwd_context.hash(password)

from typing import Optional

def create_access_token(subject: Union[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    if expires_delta is not None:
        expire = datetime.utcnow(timezone.utc) + expires_delta
    else:
        expire = datetime.utcnow(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(subject: Union[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    if expires_delta is not None:
        expire = datetime.utcnow(timezone.utc) + expires_delta
    else:
        expire = datetime.utcnow(timezone.utc) + timedelta(minutes=REFRESH_TOKEN_EXPIRE_MINUTES)

    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, JWT_REFRESH_SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decodedJWT(jwtoken: str):
    if not jwtoken: return None
    return jwt.decode(jwtoken, JWT_SECRET_KEY, algorithms=[ALGORITHM])

def get_user_id_from_token(token: str, item: str):
    if not token: 
        return None
    try:
        payload = decodedJWT(token)
        if not payload:
            return None
        value = payload.get(item)
        if item == "sub":
            try:
                return int(value)
            except (ValueError, TypeError):
                return None
        return value
    except:
        return None
    
def generate_otp(length=6):
    otp = ''.join(str(random.randint(0, 9)) for _ in range(length))
    hashed_otp = hash_password(otp)
    return otp, hashed_otp