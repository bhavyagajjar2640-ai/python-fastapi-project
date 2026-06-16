from fastapi import FastAPI, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.core import messages
from app.core.logger import logger
from app.utils.response import error_response


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def http_exception_handler(_: Request, exc: HTTPException):
        logger.warning(messages.LOG_HTTP_EXCEPTION, exc.status_code, exc.detail)
        if isinstance(exc.detail, dict) and {
            messages.KEY_SUCCESS,
            messages.KEY_STATUS_CODE,
            messages.KEY_MESSAGE,
            messages.KEY_ERROR,
        } <= set(exc.detail):
            content = exc.detail
        else:
            content = error_response(
                status_code=exc.status_code,
                message=messages.REQUEST_FAILED,
                error=exc.detail,
            )
        return JSONResponse(status_code=exc.status_code, content=content)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(_: Request, exc: RequestValidationError):
        logger.warning(messages.LOG_VALIDATION_FAILED, exc.errors())
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=error_response(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                message=messages.VALIDATION_FAILED,
                error=jsonable_encoder(exc.errors()),
            ),
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_exception_handler(_: Request, exc: SQLAlchemyError):
        logger.exception(messages.LOG_DB_OP_FAILED)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_response(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                message=messages.DB_OPERATION_FAILED,
                error=str(exc.__cause__ or exc),
            ),
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(_: Request, exc: Exception):
        logger.exception(messages.LOG_UNHANDLED_EXCEPTION)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_response(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                message=messages.INTERNAL_SERVER_ERROR,
                error=str(exc),
            ),
        )
