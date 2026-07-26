from sqlalchemy.orm import Session
from decimal import Decimal
from typing import Optional
from app.repositories.ledger_repo import LedgerRepository
from app.models.ledger_entry import LedgerEntry


class LedgerService:
    """
    Owns all ledger operations.
    Ledger entries are APPEND-ONLY — this service never updates or deletes.
    Called by InvoiceService and PaymentService to record financial events.
    """

    def __init__(self, db: Session):
        self.repo = LedgerRepository(db)

    def record_invoice_created(self, customer_id: int, invoice_id: int,
                                amount: Decimal, currency: str) -> LedgerEntry:
        return self.repo.create(
            customer_id=customer_id,
            invoice_id=invoice_id,
            entry_type="invoice_created",
            amount=amount,
            currency=currency,
            reference_id=f"invoice_{invoice_id}",
            description=f"Invoice #{invoice_id} created for amount {amount} {currency}",
        )

    def record_payment_success(self, customer_id: int, invoice_id: int,
                                amount: Decimal, currency: str,
                                provider_reference: Optional[str]) -> LedgerEntry:
        return self.repo.create(
            customer_id=customer_id,
            invoice_id=invoice_id,
            entry_type="payment_success",
            amount=amount,
            currency=currency,
            reference_id=provider_reference,
            description=f"Payment of {amount} {currency} succeeded for invoice #{invoice_id}",
        )

    def record_payment_failure(self, customer_id: int, invoice_id: int,
                                amount: Decimal, currency: str,
                                provider_reference: Optional[str],
                                failure_reason: Optional[str]) -> LedgerEntry:
        return self.repo.create(
            customer_id=customer_id,
            invoice_id=invoice_id,
            entry_type="payment_failure",
            amount=amount,
            currency=currency,
            reference_id=provider_reference,
            description=f"Payment of {amount} {currency} failed for invoice #{invoice_id}. Reason: {failure_reason}",
        )

    def get_customer_ledger(self, customer_id: int) -> list[LedgerEntry]:
        return self.repo.get_by_customer(customer_id)
