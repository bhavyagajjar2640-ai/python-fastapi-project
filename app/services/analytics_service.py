import csv
import io
from typing import Optional
from sqlalchemy import func, desc
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.tracking import UserActivityLog

class AnalyticsService:

    @staticmethod
    def build_filtered_query(
        db: Session, 
        start_date: Optional[datetime] = None, 
        end_date: Optional[datetime] = None, 
        user_email: Optional[str] = None, 
        event_type: Optional[str] = None
    ):
        query = db.query(UserActivityLog)
        
        if start_date:
            query = query.filter(UserActivityLog.event_timestamp >= start_date)
        if end_date:
            query = query.filter(UserActivityLog.event_timestamp <= end_date)
        if user_email:
            query = query.filter(UserActivityLog.user_email == user_email)
        if event_type:
            query = query.filter(UserActivityLog.event_type == event_type)
            
        return query.order_by(UserActivityLog.event_timestamp.desc())

    @staticmethod
    def generate_csv_stream(db_query):
        """
        Uses yield_per(1000) so we never load the whole database table into RAM.
        Outputs directly to StreamingResponse compatible generator.
        """
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write headers
        writer.writerow(["Log ID", "Email", "Event Type", "Event Timestamp", "Product ID", "Category ID", "Session ID"])
        yield output.getvalue()
        output.seek(0)
        output.truncate(0)
        
        for row in db_query.yield_per(1000):
            writer.writerow([
                row.id,
                row.user_email or "Anonymous",
                row.event_type,
                row.event_timestamp.isoformat() if row.event_timestamp else "",
                row.metadata_payload.get("product_id", ""),
                row.metadata_payload.get("category_id", ""),
                row.session_id or ""
            ])
            # Yield this chunk and clear memory
            yield output.getvalue()
            output.seek(0)
            output.truncate(0)

    @staticmethod
    def get_visualization_data(db: Session, start_date=None, end_date=None):
        base_query = db.query(UserActivityLog)
        if start_date:
            base_query = base_query.filter(UserActivityLog.event_timestamp >= start_date)
        if end_date:
            base_query = base_query.filter(UserActivityLog.event_timestamp <= end_date)

        # 1. Most Clicked Categories
        category_stats = base_query.filter(
            UserActivityLog.event_type == "CATEGORY_CLICK"
        ).with_entities(
            UserActivityLog.metadata_payload['category_id'].astext.label('cat_str_id'),
            func.count(UserActivityLog.id).label('clicks')
        ).group_by('cat_str_id').order_by(desc('clicks')).limit(5).all()

        # 2. Most Viewed Products 
        product_stats = base_query.filter(
            UserActivityLog.event_type == "PRODUCT_VIEW"
        ).with_entities(
            UserActivityLog.metadata_payload['product_id'].astext.label('prod_str_id'),
            func.count(UserActivityLog.id).label('views')
        ).group_by('prod_str_id').order_by(desc('views')).limit(5).all()

        # 3. Activity Trends Over Time
        from sqlalchemy import cast, Date
        trend_stats = base_query.with_entities(
            cast(UserActivityLog.event_timestamp, Date).label('day'),
            func.count(UserActivityLog.id).label('event_count')
        ).group_by('day').order_by('day').all()

        return {
            "top_categories": [{"category_id": r.cat_str_id, "clicks": r.clicks} for r in category_stats if r.cat_str_id],
            "top_products": [{"product_id": r.prod_str_id, "views": r.views} for r in product_stats if r.prod_str_id],
            "daily_trends": [{"date": str(r.day), "events_count": r.event_count} for r in trend_stats if r.day]
        }
