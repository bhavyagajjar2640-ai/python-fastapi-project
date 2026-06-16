import logging
from typing import List, Optional
from app.core import messages
from app.database.connection import SessionLocal
from app.schemas.tracking import TrackingEvent
from app.repository.tracking_repository import TrackingRepository

logger = logging.getLogger("app_logger")

class TrackingService:
    @staticmethod
    def process_events(events: List[TrackingEvent], user_email: Optional[str] = None):
        """
        Process events asynchronously. 
        We instantiate a new SessionLocal because this runs in a BackgroundTask 
        after the main request (and its db session) has closed.
        """
        if not events:
            return
            
        db = SessionLocal()
        try:
            inserted_count = TrackingRepository.bulk_insert(db, events, user_email)
            logger.info(messages.LOG_TRACKING_EVENTS_SAVED, inserted_count)
        except Exception as e:
            logger.error(f"Failed to process tracking events: {str(e)}")
            # In a production system over message queue, we might want to NACK the message or push to DLQ here
        finally:
            db.close()
