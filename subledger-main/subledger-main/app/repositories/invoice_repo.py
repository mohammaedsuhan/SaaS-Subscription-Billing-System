from sqlalchemy.orm import Session
from typing import Optional
from decimal import Decimal
from datetime import datetime
from app.models.invoice import Invoice


class InvoiceRepository:
    """
    Owns all DB operations for Invoice.
    """

    def __init__(self, db: Session):
        self.db = db

    def create(self, subscription_id: int, customer_id: int, amount_due: Decimal,
               currency: str, period_start: Optional[datetime],
               period_end: Optional[datetime], due_date: Optional[datetime]) -> Invoice:
        invoice = Invoice(
            subscription_id=subscription_id,
            customer_id=customer_id,
            amount_due=amount_due,
            amount_paid=Decimal("0"),
            currency=currency,
            status="issued",
            period_start=period_start,
            period_end=period_end,
            due_date=due_date,
        )
        self.db.add(invoice)
        self.db.commit()
        self.db.refresh(invoice)
        return invoice

    def get_by_id(self, invoice_id: int) -> Optional[Invoice]:
        return self.db.query(Invoice).filter(Invoice.id == invoice_id).first()

    def update_payment(self, invoice: Invoice, amount_paid: Decimal, status: str) -> Invoice:
        invoice.amount_paid = amount_paid
        invoice.status = status
        self.db.commit()
        self.db.refresh(invoice)
        return invoice
