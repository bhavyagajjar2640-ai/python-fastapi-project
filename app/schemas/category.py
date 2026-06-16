from datetime import datetime
import re
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.core import messages


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError(messages.VAL_CAT_NAME_EMPTY)
        if not re.fullmatch(messages.REGEX_CAT_NAME, cleaned_value):
            raise ValueError(messages.VAL_CAT_NAME_LETTERS)
        return cleaned_value


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime
    updated_at: Optional[datetime] = None


class CategoryListResponse(BaseModel):
    total: int
    page: int
    limit: int
    is_next: bool
    is_previous: bool
    items: list[CategoryResponse]
