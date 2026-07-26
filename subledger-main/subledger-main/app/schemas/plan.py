from pydantic import BaseModel, field_validator
from typing import Optional
from decimal import Decimal
from datetime import datetime


class PlanCreate(BaseModel):
    name: str
    description: Optional[str] = None
    billing_cycle: str  # monthly, quarterly, yearly, custom
    price: Decimal
    currency: str = "USD"

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v):
        # Business rule: Plan price must be greater than 0
        if v <= 0:
            raise ValueError("Plan price must be greater than 0")
        return v

    @field_validator("billing_cycle")
    @classmethod
    def billing_cycle_must_be_valid(cls, v):
        allowed = {"monthly", "quarterly", "yearly", "custom"}
        if v not in allowed:
            raise ValueError(f"billing_cycle must be one of {allowed}")
        return v


class PlanUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    status: Optional[str] = None

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError("Plan price must be greater than 0")
        return v


class PlanResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    billing_cycle: str
    price: Decimal
    currency: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
