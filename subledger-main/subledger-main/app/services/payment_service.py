from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from decimal import Decimal
from app.repositories.invoice_repo import InvoiceRepository
from app.repositories.payment_repo import PaymentRepository
from app.services.ledger_service import LedgerService
from app.schemas.payment import PaymentRecordRequest, PaymentRecordResponse, PaymentAttemptResponse
from app.models.payment_attempt import PaymentAttempt


class PaymentService:
    """
    Owns payment recording business logic.

    Payment recording flow:
    1. Fetch invoice via InvoiceRepository
    2. Validate invoice exists and payment amount is valid
    3. Create PaymentAttempt record
    4. If failed: store failure reason, do NOT increase amount_paid
    5. If succeeded: update amount_paid and invoice status
    6. Create ledger entry
    7. Return payment attempt + updated invoice status

    Business rules enforced:
    - Payment cannot exceed remaining unpaid amount
    - Failed payment does not increase amount_paid
    - Fully paid invoice → "paid" status
    - Partial payment → "partially_paid" status
    """

    def __init__(self, db: Session):
        self.invoice_repo = InvoiceRepository(db)
        self.payment_repo = PaymentRepository(db)
        self.ledger_service = LedgerService(db)

    def record_payment(self, data: PaymentRecordRequest) -> PaymentRecordResponse:
        # Step 1: Fetch invoice
        invoice = self.invoice_repo.get_by_id(data.invoice_id)

        # Step 2: Validate invoice exists
        if not invoice:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Invoice {data.invoice_id} not found",
            )

        amount = Decimal(str(data.amount))
        amount_due = Decimal(str(invoice.amount_due))
        amount_paid = Decimal(str(invoice.amount_paid))
        remaining = amount_due - amount_paid

        # Business rule: A successful payment cannot exceed the remaining unpaid amount
        if data.status == "success" and amount > remaining:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Payment amount {amount} exceeds remaining unpaid amount {remaining}",
            )

        # Step 3: Create payment attempt record
        attempt = self.payment_repo.create(
            invoice_id=data.invoice_id,
            amount=amount,
            currency=data.currency,
            status=data.status,
            provider_reference=data.provider_reference,
            failure_reason=data.failure_reason,
        )

        # Steps 4 & 5: Handle success vs failure
        if data.status == "failed":
            # Business rule: Failed payment does not increase amount_paid
            self.ledger_service.record_payment_failure(
                customer_id=invoice.customer_id,
                invoice_id=invoice.id,
                amount=amount,
                currency=data.currency,
                provider_reference=data.provider_reference,
                failure_reason=data.failure_reason,
            )
            new_invoice_status = invoice.status

        else:  # success
            new_amount_paid = amount_paid + amount

            # Business rule: Fully paid → "paid"; partial → "partially_paid"
            if new_amount_paid >= amount_due:
                new_invoice_status = "paid"
            else:
                new_invoice_status = "partially_paid"

            # Step 6: Update invoice
            self.invoice_repo.update_payment(invoice, new_amount_paid, new_invoice_status)

            # Create ledger entry
            self.ledger_service.record_payment_success(
                customer_id=invoice.customer_id,
                invoice_id=invoice.id,
                amount=amount,
                currency=data.currency,
                provider_reference=data.provider_reference,
            )

            amount_paid = new_amount_paid  # update for response

        # Step 7: Return response
        return PaymentRecordResponse(
            payment_attempt=PaymentAttemptResponse.model_validate(attempt),
            invoice_status=new_invoice_status,
            invoice_amount_paid=amount_paid,
            invoice_amount_due=amount_due,
        )
