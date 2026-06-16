from typing import List
from sqlalchemy.orm import Session
from app.models.tracking import UserActivityLog
from app.schemas.tracking import TrackingEvent

class TrackingRepository:
    @staticmethod
    def bulk_insert(db: Session, events: List[TrackingEvent], user_email: str = None) -> int:
        db_events = [
            UserActivityLog(
                user_email=user_email,
                event_type=event.event_type,
                session_id=event.session_id,
                metadata_payload=event.metadata,
                event_timestamp=event.timestamp
            )
            for event in events
        ]
        
        # Using bulk_save_objects for efficiency on high volume inserts
        db.bulk_save_objects(db_events)
        db.commit()
        return len(db_events)
