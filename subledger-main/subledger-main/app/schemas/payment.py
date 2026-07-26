from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import datetime


class PaymentRecordRequest(BaseModel):
    invoice_id: int
    amount: Decimal
    currency: str = "USD"
    status: str  # success, failed
    provider_reference: Optional[str] = None
    failure_reason: Optional[str] = None


class PaymentAttemptResponse(BaseModel):
    id: int
    invoice_id: int
    amount: Decimal
    currency: str
    status: str
    provider_reference: Optional[str]
    failure_reason: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class PaymentRecordResponse(BaseModel):
    payment_attempt: PaymentAttemptResponse
    invoice_status: str
    invoice_amount_paid: Decimal
    invoice_amount_due: Decimal
