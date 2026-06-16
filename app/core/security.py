from datetime import  timedelta
from typing import Union
import jwt
from passlib.context import CryptContext
from app.core.config import settings

from app.utils.timezone import get_now_cst

from app.core import messages

pwd_context = CryptContext(schemes=[messages.BCRYPT], deprecated=messages.AUTO)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Union[timedelta, None] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = get_now_cst() + expires_delta
    else:
        expire = get_now_cst() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({messages.EXP: expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt
