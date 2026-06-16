from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core import messages
from app.core.deps import get_admin_user
from app.database.connection import get_db
from app.services.analytics_service import AnalyticsService
from app.utils.response import success_response

router = APIRouter(prefix="/admin/analytics", tags=[messages.TAG_ANALYTICS])

@router.get("/export.csv", status_code=status.HTTP_200_OK)
def export_csv_logs(
    start_date: Optional[datetime] = Query(None, description="Filter logs starting from this date"),
    end_date: Optional[datetime] = Query(None, description="Filter logs up to this date"),
    user_email: Optional[str] = Query(None, description="Filter logs for a specific user"),
    event_type: Optional[str] = Query(None, description="Filter logs by event type"),
    db: Session = Depends(get_db),
    admin_user: str = Depends(get_admin_user)
):
    """
    Downloads an analytics CSV export using high-efficiency SQL generators.
    """
    query = AnalyticsService.build_filtered_query(db, start_date, end_date, user_email, event_type)
    
    response = StreamingResponse(AnalyticsService.generate_csv_stream(query), media_type="text/csv")
    response.headers["Content-Disposition"] = 'attachment; filename="analytics_export.csv"'
    return response

@router.get("/visualizations", status_code=status.HTTP_200_OK)
def export_visualizations(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    admin_user: str = Depends(get_admin_user)
):
    """
    Returns aggregated JSON statistical vectors representing user activity logs 
    ready to be digested by interactive frontend charting solutions.
    """
    data = AnalyticsService.get_visualization_data(db, start_date, end_date)
    return success_response(
        status_code=status.HTTP_200_OK,
        message=messages.VISUALIZATION_DATA_GENERATED,
        data=data
    )
