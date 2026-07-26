from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from app.repositories.subscription_repo import SubscriptionRepository
from app.repositories.plan_repo import PlanRepository
from app.repositories.customer_repo import CustomerRepository
from app.schemas.subscription import SubscriptionCreate
from app.models.subscription import Subscription


class SubscriptionService:
    """
    Owns business logic for Subscriptions.
    Business rules enforced here:
      - Cannot subscribe to an inactive plan
      - Cannot have two active subscriptions to the same plan
    """

    def __init__(self, db: Session):
        self.repo = SubscriptionRepository(db)
        self.plan_repo = PlanRepository(db)
        self.customer_repo = CustomerRepository(db)

    def _calculate_period(self, billing_cycle: str):
        """Calculate period_start and period_end based on billing cycle."""
        now = datetime.now(timezone.utc)
        if billing_cycle == "monthly":
            return now, now + timedelta(days=30)
        elif billing_cycle == "quarterly":
            return now, now + timedelta(days=90)
        elif billing_cycle == "yearly":
            return now, now + timedelta(days=365)
        else:
            return now, now + timedelta(days=30)  # default for custom

    def create_subscription(self, data: SubscriptionCreate) -> Subscription:
        # Verify customer exists
        customer = self.customer_repo.get_by_id(data.customer_id)
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer {data.customer_id} not found",
            )

        # Fetch the plan
        plan = self.plan_repo.get_by_id(data.plan_id)
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Plan {data.plan_id} not found",
            )

        # Business rule: Cannot subscribe to an inactive plan
        if plan.status != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot create a subscription for an inactive plan",
            )

        # Business rule: No duplicate active subscriptions to the same plan
        existing = self.repo.get_active_subscription_for_plan(data.customer_id, data.plan_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Customer already has an active subscription to this plan",
            )

        period_start, period_end = self._calculate_period(plan.billing_cycle)

        return self.repo.create(
            customer_id=data.customer_id,
            plan_id=data.plan_id,
            period_start=period_start,
            period_end=period_end,
        )

    def list_subscriptions(self) -> list[Subscription]:
        return self.repo.get_all()

    def get_subscription(self, subscription_id: int) -> Subscription:
        sub = self.repo.get_by_id(subscription_id)
        if not sub:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Subscription {subscription_id} not found",
            )
        return sub

    def cancel_subscription(self, subscription_id: int) -> Subscription:
        sub = self.get_subscription(subscription_id)
        if sub.status == "cancelled":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Subscription is already cancelled",
            )
        return self.repo.cancel(sub)
