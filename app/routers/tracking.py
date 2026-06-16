import logging
from typing import Optional
from fastapi import APIRouter, Depends, status, BackgroundTasks
from app.core import messages
from app.core.deps import get_optional_user
from app.schemas.tracking import TrackingEventBatch
from app.services.tracking_service import TrackingService
from app.utils.response import success_response

router = APIRouter(prefix="/tracking", tags=[messages.TAG_TRACKING])
logger = logging.getLogger("app_logger")

@router.post("/events", status_code=status.HTTP_202_ACCEPTED)
async def log_events(
    payload: TrackingEventBatch,
    background_tasks: BackgroundTasks,
    user_email: Optional[str] = Depends(get_optional_user)
):
    """
    Accepts tracking events from clients and queues them for async database writing.
    Can be called anonymously or with a Bearer token.
    """
    # Log that we've received them (optional, but good for debugging)
    logger.info(messages.LOG_TRACKING_EVENTS_QUEUED, len(payload.events))
    
    # Offload the database I/O to a background task so we don't block the HTTP request
    background_tasks.add_task(
        TrackingService.process_events,
        events=payload.events,
        user_email=user_email
    )
    
    return success_response(
        status_code=status.HTTP_202_ACCEPTED,
        message=messages.TRACKING_EVENTS_ACCEPTED
    )
