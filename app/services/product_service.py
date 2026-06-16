from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core import messages
from app.core.logger import logger
from app.models.product import Product
from app.repository.categories_repository import CategoryRepository
from app.repository.products_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate
from app.utils.response import error_response


class ProductService:
    @staticmethod
    def create_product(db: Session, payload: ProductCreate):
        logger.info(
            messages.LOG_PRODUCT_CREATE,
            payload.name,
            payload.category_id,
            payload.price,
        )
        category = CategoryRepository.get_by_id(db, payload.category_id)
        if not category:
            logger.warning(messages.LOG_PRODUCT_CREATE_CAT_FAIL, payload.category_id)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response(
                    status_code=status.HTTP_404_NOT_FOUND,
                    message=messages.CATEGORY_NOT_FOUND,
                    error=messages.ERR_TEMPLATE_CAT_ID_NOT_FOUND.format(payload.category_id),
                ),
            )
        product = Product(**payload.model_dump())
        created_product = ProductRepository.create(db, product)
        logger.info(messages.LOG_PRODUCT_CREATED, created_product.id)
        return ProductRepository.get_by_id(db, created_product.id)

    @staticmethod
    def get_products(
        db: Session,
        page: int,
        limit: int,
        search: Optional[str],
        category_id: Optional[int],
        min_price: Optional[float],
        max_price: Optional[float],
        sort_by: str,
        order: str,
    ):
        if min_price is not None and max_price is not None and min_price > max_price:
            logger.warning(
                messages.LOG_PRODUCT_PRICE_RANGE_FAIL,
                min_price,
                max_price,
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_response(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    message=messages.INVALID_PRICE_RANGE,
                    error=messages.INVALID_PRICE_RANGE_DETAIL,
                ),
            )

        query = ProductRepository.base_query(db)
        query = ProductRepository.apply_filters(
            query=query,
            search=search,
            category_id=category_id,
            min_price=min_price,
            max_price=max_price,
        )
        total = query.count()
        query = ProductRepository.apply_sorting(query, sort_by, order)
        items = ProductRepository.paginate(query, page, limit)
        logger.info(
            messages.LOG_PRODUCT_FETCH_PAGE,
            page,
            limit,
            total,
            search,
            category_id,
            min_price,
            max_price,
            sort_by,
            order,
        )
        return {messages.KEY_TOTAL: total, messages.KEY_ITEMS: items}

    @staticmethod
    def get_product_by_id(db: Session, product_id: int):
        product = ProductRepository.get_by_id(db, product_id)
        if not product:
            logger.warning(messages.LOG_PRODUCT_NOT_FOUND, product_id)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response(
                    status_code=status.HTTP_404_NOT_FOUND,
                    message=messages.PRODUCT_NOT_FOUND,
                    error=messages.ERR_TEMPLATE_PROD_ID_NOT_FOUND.format(product_id),
                ),
            )
        logger.info(messages.LOG_PRODUCT_FETCHED, product_id)
        return product

    @staticmethod
    def update_product(db: Session, product_id: int, payload: ProductUpdate):
        logger.info(messages.LOG_PRODUCT_UPDATE_START, product_id)
        product = ProductService.get_product_by_id(db, product_id)

        update_data = payload.model_dump(exclude_unset=True)
        if messages.KEY_CATEGORY_ID in update_data:
            category = CategoryRepository.get_by_id(db, update_data[messages.KEY_CATEGORY_ID])
            if not category:
                logger.warning(
                    messages.LOG_PRODUCT_UPDATE_CAT_FAIL,
                    update_data[messages.KEY_CATEGORY_ID],
                )
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=error_response(
                        status_code=status.HTTP_404_NOT_FOUND,
                        message=messages.CATEGORY_NOT_FOUND,
                        error=messages.ERR_TEMPLATE_CAT_ID_NOT_FOUND.format(update_data[messages.KEY_CATEGORY_ID]),
                    ),
                )

        updated_product = ProductRepository.update(db, product, update_data)
        logger.info(messages.LOG_PRODUCT_UPDATE_SUCCESS, updated_product.id)
        return ProductRepository.get_by_id(db, updated_product.id)

    @staticmethod
    def soft_delete_product(db: Session, product_id: int):
        logger.info(messages.LOG_PRODUCT_DELETE_START, product_id)
        product = ProductService.get_product_by_id(db, product_id)
        deleted_product = ProductRepository.soft_delete(db, product)
        logger.info(messages.LOG_PRODUCT_DELETE_SUCCESS, deleted_product.id)
        return deleted_product
