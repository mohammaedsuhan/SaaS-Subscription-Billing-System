from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.services.plan_service import PlanService
from app.schemas.plan import PlanCreate, PlanUpdate, PlanResponse

router = APIRouter(prefix="/plans", tags=["Plans"])


@router.post("", response_model=PlanResponse, status_code=201)
def create_plan(data: PlanCreate, db: Session = Depends(get_db)):
    """Create a new billing plan."""
    return PlanService(db).create_plan(data)


@router.get("", response_model=list[PlanResponse])
def list_plans(db: Session = Depends(get_db)):
    """List all plans."""
    return PlanService(db).list_plans()


@router.get("/{plan_id}", response_model=PlanResponse)
def get_plan(plan_id: int, db: Session = Depends(get_db)):
    """Fetch a single plan by ID."""
    return PlanService(db).get_plan(plan_id)


@router.patch("/{plan_id}", response_model=PlanResponse)
def update_plan(plan_id: int, data: PlanUpdate, db: Session = Depends(get_db)):
    """Update plan fields."""
    return PlanService(db).update_plan(plan_id, data)


@router.patch("/{plan_id}/deactivate", response_model=PlanResponse)
def deactivate_plan(plan_id: int, db: Session = Depends(get_db)):
    """Deactivate a plan. Active subscriptions are not affected."""
    return PlanService(db).deactivate_plan(plan_id)
