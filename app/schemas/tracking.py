from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, ConfigDict, Field

class TrackingEvent(BaseModel):
    event_type: str = Field(..., min_length=1, max_length=50)
    # Default to current UTC time if mobile client doesn't provide it
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    session_id: Optional[str] = Field(default=None, max_length=255)
    # Extra data like product_id, category_id, search_term
    metadata: Dict[str, Any] = Field(default_factory=dict)

class TrackingEventBatch(BaseModel):
    # Enforce batch limit to protect backend memory
    events: List[TrackingEvent] = Field(..., max_length=100)
