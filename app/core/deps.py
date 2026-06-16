from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader
import jwt
from pydantic import ValidationError
from app.core.config import settings

from app.core import messages

api_key_header = APIKeyHeader(name=messages.ACCESS_TOKEN, auto_error=False)

def get_current_user(token: str = Depends(api_key_header)):
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=messages.UNAUTHORIZED,
            headers={messages.WWW_AUTHENTICATE: messages.BEARER},
        )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get(messages.SUB)
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=messages.UNAUTHORIZED,
                headers={messages.WWW_AUTHENTICATE: messages.BEARER},
            )
        return email
    except (jwt.PyJWTError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=messages.UNAUTHORIZED,
            headers={messages.WWW_AUTHENTICATE: messages.BEARER},
        )

def get_optional_user(token: str = Depends(api_key_header)):
    if not token:
        return None
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload.get(messages.SUB)
    except (jwt.PyJWTError, ValidationError):
        return None

def get_admin_user(current_email: str = Depends(get_current_user)):
    """
    Enforces Role-Based Access Control ensuring only admins can hit a route.
    Using explicit email checks for the assessment scope.
    """
    # Hardcoded for the scope of this project, but usually points to a `is_admin` database column.
    ADMIN_EMAILS = {"admin@example.com", "bhavya@gmail.com"}
    
    if current_email not in ADMIN_EMAILS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=messages.FORBIDDEN_ADMIN_ONLY
        )
    return current_email
