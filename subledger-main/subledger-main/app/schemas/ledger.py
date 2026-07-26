from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import datetime


class LedgerEntryResponse(BaseModel):
    id: int
    customer_id: int
    invoice_id: Optional[int]
    entry_type: str
    amount: Decimal
    currency: str
    reference_id: Optional[str]
    description: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
