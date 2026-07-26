from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Optional
from app.repositories.invoice_repo import InvoiceRepository
from app.repositories.subscription_repo import SubscriptionRepository
from app.repositories.plan_repo import PlanRepository
from app.services.ledger_service import LedgerService
from app.models.invoice import Invoice


class InvoiceService:
    """
    Owns invoice generation business logic.

    Invoice generation flow:
    1. Fetch subscription via SubscriptionRepository
    2. Verify subscription exists and is active
    3. Fetch plan to get price snapshot at generation time
    4. Calculate amount_due and billing period
    5. Create invoice via InvoiceRepository
    6. Create invoice_created ledger entry via LedgerService
    7. Return invoice
    """

    def __init__(self, db: Session):
        self.subscription_repo = SubscriptionRepository(db)
        self.plan_repo = PlanRepository(db)
        self.invoice_repo = InvoiceRepository(db)
        self.ledger_service = LedgerService(db)

    def generate_invoice(self, subscription_id: int,
                         period_start: Optional[datetime] = None,
                         period_end: Optional[datetime] = None) -> Invoice:
        # Step 1: Fetch subscription
        subscription = self.subscription_repo.get_by_id(subscription_id)

        # Step 2: Verify subscription exists and is active
        if not subscription:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Subscription {subscription_id} not found",
            )
        if subscription.status != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot generate invoice for a non-active subscription",
            )

        # Step 3: Fetch plan — amount_due comes from plan price at invoice time
        plan = self.plan_repo.get_by_id(subscription.plan_id)
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Associated plan not found",
            )

        # Step 4: Calculate billing period
        now = datetime.now(timezone.utc)
        billing_start = period_start or subscription.current_period_start or now
        billing_end = period_end or subscription.current_period_end or (now + timedelta(days=30))
        due_date = billing_end + timedelta(days=7)  # due 7 days after period end

        # Step 5: Create invoice
        # Business rule: amount_due comes from plan price at invoice generation time
        invoice = self.invoice_repo.create(
            subscription_id=subscription_id,
            customer_id=subscription.customer_id,
            amount_due=Decimal(str(plan.price)),
            currency=plan.currency,
            period_start=billing_start,
            period_end=billing_end,
            due_date=due_date,
        )

        # Step 6: Create ledger entry
        self.ledger_service.record_invoice_created(
            customer_id=subscription.customer_id,
            invoice_id=invoice.id,
            amount=Decimal(str(plan.price)),
            currency=plan.currency,
        )

        # Step 7: Return invoice
        return invoice

    def get_invoice(self, invoice_id: int) -> Invoice:
        invoice = self.invoice_repo.get_by_id(invoice_id)
        if not invoice:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Invoice {invoice_id} not found",
            )
        return invoice
