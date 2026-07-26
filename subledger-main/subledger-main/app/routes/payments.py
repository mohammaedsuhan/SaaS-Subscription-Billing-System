from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.services.payment_service import PaymentService
from app.schemas.payment import PaymentRecordRequest, PaymentRecordResponse

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/record", response_model=PaymentRecordResponse, status_code=201)
def record_payment(data: PaymentRecordRequest, db: Session = Depends(get_db)):
    """
    Record a payment attempt (success or failure) for an invoice.
    - Successful payments update amount_paid and invoice status.
    - Failed payments are logged but do not change amount_paid.
    - Both create a ledger entry.
    """
    return PaymentService(db).record_payment(data)
