from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.services.subscription_service import SubscriptionService
from app.schemas.subscription import SubscriptionCreate, SubscriptionResponse

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


@router.post("", response_model=SubscriptionResponse, status_code=201)
def create_subscription(data: SubscriptionCreate, db: Session = Depends(get_db)):
    """
    Create a subscription for a customer on a plan.
    Fails if plan is inactive or customer already has an active subscription to the same plan.
    """
    return SubscriptionService(db).create_subscription(data)


@router.get("", response_model=list[SubscriptionResponse])
def list_subscriptions(db: Session = Depends(get_db)):
    """List all subscriptions."""
    return SubscriptionService(db).list_subscriptions()


@router.patch("/{subscription_id}/cancel", response_model=SubscriptionResponse)
def cancel_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """Cancel an active subscription."""
    return SubscriptionService(db).cancel_subscription(subscription_id)
