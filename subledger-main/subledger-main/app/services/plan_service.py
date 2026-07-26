from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.plan_repo import PlanRepository
from app.schemas.plan import PlanCreate, PlanUpdate
from app.models.plan import Plan


class PlanService:
    """
    Owns business logic for Plans.
    Validates price, billing_cycle, and status transitions.
    Delegates all DB work to PlanRepository.
    """

    def __init__(self, db: Session):
        self.repo = PlanRepository(db)

    def create_plan(self, data: PlanCreate) -> Plan:
        # Business rule: price > 0 is already checked by Pydantic schema
        # but we enforce it here too as defence-in-depth
        if data.price <= 0:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Plan price must be greater than 0",
            )
        return self.repo.create(
            name=data.name,
            description=data.description,
            billing_cycle=data.billing_cycle,
            price=data.price,
            currency=data.currency,
        )

    def get_plan(self, plan_id: int) -> Plan:
        plan = self.repo.get_by_id(plan_id)
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Plan {plan_id} not found",
            )
        return plan

    def list_plans(self) -> list[Plan]:
        return self.repo.get_all()

    def update_plan(self, plan_id: int, data: PlanUpdate) -> Plan:
        plan = self.get_plan(plan_id)
        return self.repo.update(plan, **data.model_dump(exclude_none=True))

    def deactivate_plan(self, plan_id: int) -> Plan:
        plan = self.get_plan(plan_id)
        if plan.status == "inactive":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Plan is already inactive",
            )
        return self.repo.deactivate(plan)
