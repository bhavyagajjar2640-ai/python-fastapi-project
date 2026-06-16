from fastapi import APIRouter
from app.core import messages
from app.core.security import create_access_token
from app.schemas.auth import LoginRequest, Token
from app.core.logger import logger

router = APIRouter(prefix="/auth", tags=[messages.TAG_AUTH])

@router.post("/login", response_model=Token)
def login(payload: LoginRequest):
    logger.info(messages.LOG_LOGIN_ATTEMPT, payload.email, payload.password)
    access_token = create_access_token(data={messages.SUB: payload.email})
    return {messages.ACCESS_TOKEN: access_token}
