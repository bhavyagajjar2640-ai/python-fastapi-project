from typing import List, Optional
from app.utils.timezone import get_now_cst
from sqlalchemy.orm import Session

from app.models.category import Category


class CategoryRepository:
    @staticmethod
    def create(db: Session, name: str) -> Category:
        timestamp = get_now_cst()
        category = Category(name=name, created_at=timestamp, updated_at=timestamp)
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    @staticmethod
    def create_many(db: Session, names: List[str]) -> list[type[Category]]:
        categories = []
        for name in names:
            timestamp = get_now_cst()
            categories.append(Category(name=name, created_at=timestamp, updated_at=timestamp))
        db.add_all(categories)
        db.commit()
        category_ids = [category.id for category in categories]
        created_categories = (
            db.query(Category)
            .filter(Category.id.in_(category_ids))
            .order_by(Category.id.asc())
            .all()
        )
        category_map = {category.id: category for category in created_categories}
        return [category_map[category_id] for category_id in category_ids]

    @staticmethod
    def get_all(db: Session) -> list[type[Category]]:
        return db.query(Category).order_by(Category.id.asc()).all()

    @staticmethod
    def count(db: Session) -> int:
        return db.query(Category).count()

    @staticmethod
    def paginate(db: Session, page: int, limit: int) -> list[type[Category]]:
        offset = (page - 1) * limit
        return db.query(Category).order_by(Category.id.asc()).offset(offset).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, category_id: int) -> Optional[Category]:
        return db.query(Category).filter(Category.id == category_id).first()

    @staticmethod
    def get_by_name(db: Session, name: str) -> Optional[Category]:
        return db.query(Category).filter(Category.name.ilike(name)).first()

    @staticmethod
    def delete(db: Session, category: Category) -> None:
        db.delete(category)
        db.commit()
