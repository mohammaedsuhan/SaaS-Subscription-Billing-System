from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import datetime


class InvoiceGenerateRequest(BaseModel):
    subscription_id: int
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None


class InvoiceResponse(BaseModel):
    id: int
    subscription_id: int
    customer_id: int
    amount_due: Decimal
    amount_paid: Decimal
    currency: str
    status: str
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    due_date: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}
