from fastapi import FastAPI, Request
from app.core import messages
from app.core.exceptions import register_exception_handlers
from app.core.logger import logger
from app.database.connection import Base, engine
import app.routers.categories as categories
import app.routers.products as products
import app.routers.auth as auth
import app.routers.tracking as tracking
import app.routers.recommendations as recommendations
import app.routers.analytics as analytics

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=messages.APP_TITLE,
    version=messages.APP_VERSION,
    description=messages.APP_DESCRIPTION,
)

app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(tracking.router)
app.include_router(recommendations.router)
app.include_router(analytics.router)
register_exception_handlers(app)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(
        messages.LOG_REQUEST_INCOMING,
        request.method,
        request.url.path,
        request.url.query,
        request.client.host if request.client else messages.UNKNOWN,
    )
    response = await call_next(request)
    logger.info(
        messages.LOG_REQUEST_COMPLETED,
        request.method,
        request.url.path,
        response.status_code,
    )
    return response
