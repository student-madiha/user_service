from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class CardCreate(BaseModel):
    cardholder_name: str
    brand: Literal["visa", "mastercard", "mada", "amex"]
    last4: str = Field(pattern=r"^\d{4}$")
    expiry_month: int = Field(ge=1, le=12)
    expiry_year: int = Field(ge=2024, le=2100)
    payment_token: str
    is_default: bool = False


class CardResponse(BaseModel):
    id: int
    user_id: int
    cardholder_name: str
    brand: str
    last4: str
    expiry_month: int
    expiry_year: int
    is_default: bool
    created_at: datetime