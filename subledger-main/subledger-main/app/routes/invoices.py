from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.services.invoice_service import InvoiceService
from app.schemas.invoice import InvoiceGenerateRequest, InvoiceResponse

router = APIRouter(prefix="/invoices", tags=["Invoices"])


@router.post("/generate", response_model=InvoiceResponse, status_code=201)
def generate_invoice(data: InvoiceGenerateRequest, db: Session = Depends(get_db)):
    """
    Generate an invoice for an active subscription.
    amount_due is taken from the plan price at generation time.
    Also creates an invoice_created ledger entry.
    """
    return InvoiceService(db).generate_invoice(
        subscription_id=data.subscription_id,
        period_start=data.period_start,
        period_end=data.period_end,
    )


@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    """Fetch an invoice by ID."""
    return InvoiceService(db).get_invoice(invoice_id)
