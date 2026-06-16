from sqlalchemy import Column, DateTime, Integer, String, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import JSON

from app.database.connection import Base
from app.core import messages

# Support SQLite fallback if testing, but JSONB is native to Postgres
TypeJSON = JSONB().with_variant(JSON(), "sqlite")

class UserActivityLog(Base):
    __tablename__ = messages.TABLE_USER_ACTIVITY_LOGS

    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String(255), index=True, nullable=True) # Derived from token if exists
    event_type = Column(String(50), nullable=False, index=True)
    session_id = Column(String(255), nullable=True, index=True)
    metadata_payload = Column(TypeJSON, nullable=False, default=dict)
    
    # Store event timestamp sent from client
    event_timestamp = Column(DateTime(timezone=True), nullable=False)
    
    # Server receipt time
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
