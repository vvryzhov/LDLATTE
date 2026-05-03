from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CreatorOut(BaseModel):
    id: int
    telegram_id: int
    telegram_username: Optional[str]
    full_name: str
    phone: Optional[str]
    email: Optional[str]
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class CreatorPatch(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    telegram_username: Optional[str] = None


class CreatorRegisterBot(BaseModel):
    telegram_id: int
    telegram_username: Optional[str] = None
    full_name: str = Field(min_length=1, max_length=255)
    phone: Optional[str] = None
    email: Optional[str] = None
    consent_personal_data: bool = False
