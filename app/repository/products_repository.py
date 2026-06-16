from typing import List, Optional

from sqlalchemy import String, asc, cast, desc, or_
from sqlalchemy.orm import Query, Session, joinedload

from app.models.product import Product
from app.utils.timezone import get_now_cst
from app.core import messages


class ProductRepository:
    @staticmethod
    def create(db: Session, product: Product) -> Product:
        timestamp = get_now_cst()
        product.created_at = timestamp
        product.updated_at = timestamp
        db.add(product)
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def get_by_id(db: Session, product_id: int) -> Optional[Product]:
        return (
            db.query(Product)
            .options(joinedload(Product.category))
            .filter(Product.id == product_id, Product.is_deleted.is_(False))
            .first()
        )

    @staticmethod
    def base_query(db: Session) -> Query:
        return (
            db.query(Product)
            .options(joinedload(Product.category))
            .filter(Product.is_deleted.is_(False))
        )

    @staticmethod
    def apply_filters(
        query: Query,
        search: Optional[str] = None,
        category_id: Optional[int] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
    ) -> Query:
        if search:
            search_term = messages.TEMPLATE_SEARCH_TERM.format(search.strip())
            query = query.filter(
                or_(
                    cast(Product.id, String).ilike(search_term),
                    Product.name.ilike(search_term),
                    Product.description.ilike(search_term),
                    cast(Product.price, String).ilike(search_term),
                    cast(Product.category_id, String).ilike(search_term),
                    cast(Product.is_deleted, String).ilike(search_term),
                    cast(Product.created_at, String).ilike(search_term),
                    cast(Product.updated_at, String).ilike(search_term),
                )
            )
        if category_id is not None:
            query = query.filter(Product.category_id == category_id)
        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        if max_price is not None:
            query = query.filter(Product.price <= max_price)
        return query

    @staticmethod
    def apply_sorting(query: Query, sort_by: str, order: str) -> Query:
        sort_column = Product.price if sort_by == messages.PRICE else Product.created_at
        ordering = asc(sort_column) if order == messages.ASC else desc(sort_column)
        return query.order_by(ordering, Product.id.desc())

    @staticmethod
    def paginate(query: Query, page: int, limit: int) -> List[Product]:
        offset = (page - 1) * limit
        return query.offset(offset).limit(limit).all()

    @staticmethod
    def update(db: Session, product: Product, payload: dict) -> Product:
        for field, value in payload.items():
            setattr(product, field, value)
        product.updated_at = get_now_cst()
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def soft_delete(db: Session, product: Product) -> Product:
        product.is_deleted = True
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def soft_delete_by_category_id(db: Session, category_id: int) -> int:
        result = (
            db.query(Product)
            .filter(Product.category_id == category_id, Product.is_deleted.is_(False))
            .update({Product.is_deleted: True}, synchronize_session=False)
        )
        db.commit()
        return result
