from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timezone
from app.models.subscription import Subscription


class SubscriptionRepository:
    """
    Owns all DB operations for Subscription.
    """

    def __init__(self, db: Session):
        self.db = db

    def create(self, customer_id: int, plan_id: int,
               period_start: datetime, period_end: datetime) -> Subscription:
        subscription = Subscription(
            customer_id=customer_id,
            plan_id=plan_id,
            status="active",
            current_period_start=period_start,
            current_period_end=period_end,
        )
        self.db.add(subscription)
        self.db.commit()
        self.db.refresh(subscription)
        return subscription

    def get_by_id(self, subscription_id: int) -> Optional[Subscription]:
        return self.db.query(Subscription).filter(Subscription.id == subscription_id).first()

    def get_all(self) -> list[Subscription]:
        return self.db.query(Subscription).all()

    def get_active_subscription_for_plan(self, customer_id: int, plan_id: int) -> Optional[Subscription]:
        """
        Used by SubscriptionService to check the duplicate-active-subscription rule.
        """
        return (
            self.db.query(Subscription)
            .filter(
                Subscription.customer_id == customer_id,
                Subscription.plan_id == plan_id,
                Subscription.status == "active",
            )
            .first()
        )

    def cancel(self, subscription: Subscription) -> Subscription:
        subscription.status = "cancelled"
        subscription.cancelled_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(subscription)
        return subscription
