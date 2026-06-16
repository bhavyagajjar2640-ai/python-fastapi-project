from typing import List, Union

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.category import CategoryCreate, CategoryListResponse, CategoryResponse
from app.services.category_service import CategoryService
from app.utils.response import success_response
from app.core.deps import get_current_user
from app.core import messages

router = APIRouter(prefix="/categories", tags=[messages.TAG_CATEGORIES], dependencies=[Depends(get_current_user)])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_category(payload: Union[CategoryCreate, List[CategoryCreate]], db: Session = Depends(get_db)):
    category = CategoryService.create_category(db, payload)
    if isinstance(category, list):
        return success_response(
            status.HTTP_201_CREATED,
            messages.CATEGORIES_CREATED,
        )
    return success_response(
        status.HTTP_201_CREATED,
        messages.CATEGORY_CREATED,
    )


@router.get("", status_code=status.HTTP_200_OK)
def get_categories(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    result = CategoryService.get_categories_paginated(db, page, limit)
    return success_response(
        status.HTTP_200_OK,
        messages.CATEGORIES_FETCHED,
        CategoryListResponse(
            total=result[messages.KEY_TOTAL],
            page=page,
            limit=limit,
            is_next=result[messages.KEY_TOTAL] > page * limit,
            is_previous=page > 1,
            items=[CategoryResponse.model_validate(category).model_dump(exclude_none=True) for category in result[messages.KEY_ITEMS]],
        ).model_dump(exclude_none=True),
    )


@router.delete("/{category_id}", status_code=status.HTTP_200_OK)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    CategoryService.delete_category(db, category_id)
    return success_response(
        status.HTTP_200_OK,
        messages.CATEGORY_DELETED,
    )
