from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.customer_repo import CustomerRepository
from app.schemas.customer import CustomerCreate
from app.models.customer import Customer


class CustomerService:
    """
    Owns business logic for Customers.
    Enforces email uniqueness. Delegates DB work to CustomerRepository.
    """

    def __init__(self, db: Session):
        self.repo = CustomerRepository(db)

    def create_customer(self, data: CustomerCreate) -> Customer:
        # Business rule: Customer email must be unique
        existing = self.repo.get_by_email(data.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A customer with email '{data.email}' already exists",
            )
        return self.repo.create(
            name=data.name,
            email=data.email,
            company_name=data.company_name,
        )

    def get_customer(self, customer_id: int) -> Customer:
        customer = self.repo.get_by_id(customer_id)
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer {customer_id} not found",
            )
        return customer

    def list_customers(self) -> list[Customer]:
        return self.repo.get_all()
