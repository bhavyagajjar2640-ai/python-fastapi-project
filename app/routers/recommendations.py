from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core import messages
from app.core.deps import get_current_user
from app.database.connection import get_db
from app.services.recommendation_service import RecommendationService
from app.utils.response import success_response
from app.schemas.product import ProductResponse

router = APIRouter(prefix="/recommendations", tags=[messages.TAG_RECOMMENDATIONS])

@router.get("", status_code=status.HTTP_200_OK)
def get_recommendations(
    db: Session = Depends(get_db),
    current_user_email: str = Depends(get_current_user)
):
    """
    Analyzes historical database logs, processes via mathematical collaboration models, 
    and returns dynamically generated suggestions tailored to the specific user via Bearer identity.
    """
    raw_recs = RecommendationService.get_full_recommendations(db, current_user_email)
    
    # Process SQLAlchemy Products back into serialized JSON dictionaries
    serialized_products = [
        ProductResponse.model_validate(p).model_dump(exclude_none=True) 
        for p in raw_recs["recommended_products"]
    ]
    
    return success_response(
        status_code=status.HTTP_200_OK,
        message=messages.RECOMMENDATIONS_GENERATED,
        data={
            "recommended_category_ids": raw_recs["recommended_category_ids"],
            "recommended_products": serialized_products
        }
    )
