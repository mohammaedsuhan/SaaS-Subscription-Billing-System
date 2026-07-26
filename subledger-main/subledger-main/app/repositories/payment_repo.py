from sqlalchemy.orm import Session
from typing import Optional
from decimal import Decimal
from app.models.payment_attempt import PaymentAttempt


class PaymentRepository:
    """
    Owns all DB operations for PaymentAttempt.
    """

    def __init__(self, db: Session):
        self.db = db

    def create(self, invoice_id: int, amount: Decimal, currency: str,
               status: str, provider_reference: Optional[str],
               failure_reason: Optional[str]) -> PaymentAttempt:
        attempt = PaymentAttempt(
            invoice_id=invoice_id,
            amount=amount,
            currency=currency,
            status=status,
            provider_reference=provider_reference,
            failure_reason=failure_reason,
        )
        self.db.add(attempt)
        self.db.commit()
        self.db.refresh(attempt)
        return attempt
