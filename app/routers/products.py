from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.product import ProductListResponse, ProductResponse, ProductUpdate
from app.services.product_service import ProductService
from app.utils.response import success_response
from app.core.deps import get_current_user
from app.core import messages

router = APIRouter(prefix="/products", tags=[messages.TAG_PRODUCTS], dependencies=[Depends(get_current_user)])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product():
    return success_response(
        status.HTTP_201_CREATED,
        messages.PRODUCT_CREATED,
    )


@router.get("", status_code=status.HTTP_200_OK)
def get_products(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    search: Optional[str] = Query(default=None, min_length=1),
    category_id: Optional[int] = Query(default=None, ge=1),
    min_price: Optional[float] = Query(default=None, gt=0),
    max_price: Optional[float] = Query(default=None, gt=0),
    sort_by: str = Query(default=messages.SORT_BY_CREATED_AT, pattern=messages.SORT_PATTERN_FIELDS),
    order: str = Query(default=messages.SORT_DESC, pattern=messages.SORT_PATTERN_ORDER),
    db: Session = Depends(get_db),
):
    result = ProductService.get_products(
        db=db,
        page=page,
        limit=limit,
        search=search,
        category_id=category_id,
        min_price=min_price,
        max_price=max_price,
        sort_by=sort_by,
        order=order,
    )
    return success_response(
        status.HTTP_200_OK,
        messages.PRODUCTS_FETCHED,
        ProductListResponse(
            total=result[messages.KEY_TOTAL],
            page=page,
            limit=limit,
            is_next=result[messages.KEY_TOTAL] > page * limit,
            is_previous=page > 1,
            items=[ProductResponse.model_validate(p).model_dump(exclude_none=True) for p in result[messages.KEY_ITEMS]],
        ).model_dump(exclude_none=True),
    )


@router.get("/{product_id}", status_code=status.HTTP_200_OK)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = ProductService.get_product_by_id(db, product_id)
    return success_response(
        status.HTTP_200_OK,
        messages.PRODUCT_FETCHED,
        ProductResponse.model_validate(product).model_dump(exclude_none=True),
    )


@router.put("", status_code=status.HTTP_200_OK)
def update_product(payload: ProductUpdate, db: Session = Depends(get_db)):
    product = ProductService.update_product(db, payload.id, payload)
    return success_response(
        status.HTTP_200_OK,
        messages.PRODUCT_UPDATED,
        ProductResponse.model_validate(product).model_dump(exclude_none=True),
    )


@router.delete("/{product_id}", status_code=status.HTTP_200_OK)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    ProductService.soft_delete_product(db, product_id)
    return success_response(
        status.HTTP_200_OK,
        messages.PRODUCT_DELETED,
    )
