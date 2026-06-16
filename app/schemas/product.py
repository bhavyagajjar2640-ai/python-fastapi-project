from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.core import messages
from app.schemas.category import CategoryResponse


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    description: Optional[str] = Field(default=None, max_length=1000)
    price: float = Field(..., gt=0)
    category_id: int = Field(..., gt=0)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError(messages.VAL_PROD_NAME_EMPTY)
        return cleaned_value


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    id: int = Field(..., gt=0)
    name: Optional[str] = Field(default=None, min_length=1, max_length=150)
    description: Optional[str] = Field(default=None, max_length=1000)
    price: Optional[float] = Field(default=None, gt=0)
    category_id: Optional[int] = Field(default=None, gt=0)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError(messages.VAL_PROD_NAME_EMPTY)
        return cleaned_value


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: Optional[str]
    price: float
    category_id: int
    category_name: Optional[str] = None
    is_deleted: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    category: CategoryResponse

class ProductListItemResponse(ProductResponse):
    pass


class ProductListResponse(BaseModel):
    total: int
    page: int
    limit: int
    is_next: bool
    is_previous: bool
    items: List[ProductListItemResponse]
