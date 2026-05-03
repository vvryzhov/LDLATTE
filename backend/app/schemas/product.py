from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ProductOut(BaseModel):
    id: int
    wb_article: str
    title: str
    creator_id: int
    is_active: bool
    comment: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class ProductCreate(BaseModel):
    wb_article: str = Field(min_length=1, max_length=64)
    title: str = Field(min_length=1, max_length=512)
    creator_id: int
    is_active: bool = True
    comment: Optional[str] = None


class ProductPatch(BaseModel):
    title: Optional[str] = None
    is_active: Optional[bool] = None
    comment: Optional[str] = None
