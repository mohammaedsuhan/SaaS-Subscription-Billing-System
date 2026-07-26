from sqlalchemy.orm import Session
from typing import Optional
from app.models.customer import Customer


class CustomerRepository:
    """
    Owns all DB operations for Customer.
    """

    def __init__(self, db: Session):
        self.db = db

    def create(self, name: str, email: str, company_name: Optional[str]) -> Customer:
        customer = Customer(name=name, email=email, company_name=company_name)
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return self.db.query(Customer).filter(Customer.id == customer_id).first()

    def get_by_email(self, email: str) -> Optional[Customer]:
        return self.db.query(Customer).filter(Customer.email == email).first()

    def get_all(self) -> list[Customer]:
        return self.db.query(Customer).all()
