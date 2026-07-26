from sqlalchemy.orm import Session
from typing import Optional
from decimal import Decimal
from app.models.ledger_entry import LedgerEntry


class LedgerRepository:
    """
    Owns all DB operations for LedgerEntry.
    Ledger entries are APPEND-ONLY — no update or delete methods exist here by design.
    """

    def __init__(self, db: Session):
        self.db = db

    def create(self, customer_id: int, invoice_id: Optional[int], entry_type: str,
               amount: Decimal, currency: str, reference_id: Optional[str],
               description: Optional[str]) -> LedgerEntry:
        entry = LedgerEntry(
            customer_id=customer_id,
            invoice_id=invoice_id,
            entry_type=entry_type,
            amount=amount,
            currency=currency,
            reference_id=reference_id,
            description=description,
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry

    def get_by_customer(self, customer_id: int) -> list[LedgerEntry]:
        return (
            self.db.query(LedgerEntry)
            .filter(LedgerEntry.customer_id == customer_id)
            .order_by(LedgerEntry.created_at.asc())
            .all()
        )
