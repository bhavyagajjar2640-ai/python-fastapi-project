from typing import List, Union

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core import messages
from app.core.logger import logger
from app.models.product import Product
from app.repository.categories_repository import CategoryRepository
from app.schemas.category import CategoryCreate
from app.utils.response import error_response


class CategoryService:
    @staticmethod
    def create_category(db: Session, payload: Union[CategoryCreate, List[CategoryCreate]]):
        payloads = payload if isinstance(payload, list) else [payload]
        names = [item.name.strip() for item in payloads]

        logger.info(messages.LOG_CATEGORY_CREATE, len(names))

        duplicate_names = sorted({name for name in names if names.count(name) > 1})
        if duplicate_names:
            logger.warning(messages.LOG_CATEGORY_DUPLICATES, duplicate_names)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_response(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    message=messages.DUPLICATE_CATEGORIES,
                    error=messages.ERR_TEMPLATE_DUP_CATEGORIES.format(", ".join(duplicate_names)),
                ),
            )

        existing_names = []
        for name in names:
            if CategoryRepository.get_by_name(db, name):
                existing_names.append(name)

        if existing_names:
            logger.warning(messages.LOG_CATEGORY_EXISTS, existing_names)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_response(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    message=messages.CATEGORY_EXISTS,
                    error=messages.ERR_TEMPLATE_CAT_EXISTS.format(", ".join(existing_names)),
                ),
            )

        if len(names) == 1:
            category = CategoryRepository.create(db, names[0])
            logger.info(messages.LOG_CATEGORY_CREATED_SINGLE, category.id)
            return category

        categories = CategoryRepository.create_many(db, names)
        logger.info(messages.LOG_CATEGORY_CREATED_MANY, len(categories))
        return categories

    @staticmethod
    def get_categories(db: Session):
        categories = CategoryRepository.get_all(db)
        logger.info(messages.LOG_CATEGORY_FETCHED_ALL, len(categories))
        return categories

    @staticmethod
    def get_categories_paginated(db: Session, page: int, limit: int):
        total = CategoryRepository.count(db)
        categories = CategoryRepository.paginate(db, page, limit)
        logger.info(messages.LOG_CATEGORY_FETCHED_PAGE, page, limit, total)
        return {messages.KEY_TOTAL: total, messages.KEY_ITEMS: categories}

    @staticmethod
    def delete_category(db: Session, category_id: int):
        category = CategoryRepository.get_by_id(db, category_id)
        if not category:
            logger.warning(messages.LOG_CATEGORY_NOT_FOUND, category_id)
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_response(
                    status_code=status.HTTP_404_NOT_FOUND,
                    message=messages.CATEGORY_NOT_FOUND,
                    error=messages.CATEGORY_NOT_FOUND_DETAIL,
                ),
            )

        # Check if ANY products are still associated with this category
        product_count = db.query(Product).filter(Product.category_id == category_id).count()
        if product_count > 0:
            logger.warning(messages.LOG_CATEGORY_DELETE_PROD_BLOCKED, category_id)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_response(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    message=messages.REQUEST_FAILED,
                    error=messages.DELETE_PRODUCTS_FIRST,
                ),
            )

        # Hard delete category
        CategoryRepository.delete(db, category)
        logger.info(messages.LOG_CATEGORY_DELETED, category_id)

        return 0
