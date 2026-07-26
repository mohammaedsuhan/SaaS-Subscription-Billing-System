from sqlalchemy.orm import Session
from typing import Optional
from app.models.plan import Plan


class PlanRepository:
    """
    Owns all DB operations for Plan.
    No business logic here — only reads and writes.
    """

    def __init__(self, db: Session):
        self.db = db

    def create(self, name: str, description: Optional[str], billing_cycle: str,
               price, currency: str) -> Plan:
        plan = Plan(
            name=name,
            description=description,
            billing_cycle=billing_cycle,
            price=price,
            currency=currency,
            status="active",
        )
        self.db.add(plan)
        self.db.commit()
        self.db.refresh(plan)
        return plan

    def get_by_id(self, plan_id: int) -> Optional[Plan]:
        return self.db.query(Plan).filter(Plan.id == plan_id).first()

    def get_all(self) -> list[Plan]:
        return self.db.query(Plan).all()

    def update(self, plan: Plan, **kwargs) -> Plan:
        for key, value in kwargs.items():
            if value is not None:
                setattr(plan, key, value)
        self.db.commit()
        self.db.refresh(plan)
        return plan

    def deactivate(self, plan: Plan) -> Plan:
        plan.status = "inactive"
        self.db.commit()
        self.db.refresh(plan)
        return plan
